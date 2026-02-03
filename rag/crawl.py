import hashlib
import json
import os
import random
import re
import time
from collections import deque
from urllib.parse import urljoin, urlparse
from urllib import robotparser

import requests  # type: ignore
import trafilatura  # type: ignore
import yaml  # type: ignore
from bs4 import BeautifulSoup  # type: ignore
from tqdm import tqdm  # type: ignore


def load_config(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def normalize_url(url: str) -> str:
    url = url.split("#")[0]
    return url.rstrip("/")


def same_domain(url: str, base: str) -> bool:
    return urlparse(url).netloc == urlparse(base).netloc


def extract_links(html: str, base_url: str) -> list[str]:
    soup = BeautifulSoup(html, "html.parser")
    links = []
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if href.startswith("mailto:") or href.startswith("javascript:"):
            continue
        absolute = urljoin(base_url, href)
        links.append(absolute)
    return links


def fetch(url: str, headers: dict) -> str | None:
    try:
        resp = requests.get(url, headers=headers, timeout=20)
        if resp.status_code != 200:
            return None
        if "text/html" not in resp.headers.get("content-type", ""):
            return None
        return resp.text
    except Exception:
        return None


def load_robots_parser(robots_url: str, headers: dict) -> robotparser.RobotFileParser | None:
    try:
        resp = requests.get(robots_url, headers=headers, timeout=15)
        if resp.status_code != 200:
            return None
        rp = robotparser.RobotFileParser()
        rp.set_url(robots_url)
        rp.parse(resp.text.splitlines())
        return rp
    except Exception:
        return None


def extract_text(html: str, url: str) -> str | None:
    text = trafilatura.extract(html, url=url)
    if text:
        return text

    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
        tag.decompose()

    main = soup.find("main") or soup.find("article")
    if main:
        content = main.get_text("\n")
    else:
        content = soup.get_text("\n")

    text = "\n".join([t.strip() for t in content.splitlines() if t.strip()])
    return text or None


def extract_code_blocks(html: str) -> list[str]:
    soup = BeautifulSoup(html, "html.parser")
    blocks = []
    for pre in soup.find_all("pre"):
        code = pre.get_text("\n").strip()
        if code:
            blocks.append(code)
    return blocks


def extract_breadcrumbs(html: str) -> str | None:
    soup = BeautifulSoup(html, "html.parser")
    for selector in [
        "nav[aria-label='Breadcrumb']",
        ".breadcrumbs",
        ".breadcrumb",
        "nav.breadcrumb",
    ]:
        el = soup.select_one(selector)
        if el:
            items = [i.get_text(strip=True) for i in el.find_all(["a", "span", "li"])]
            items = [i for i in items if i]
            if items:
                return " > ".join(items)
    return None


def crawl_source(name: str, base_urls: list[str], cfg: dict, source_cfg: dict) -> list[dict]:
    max_pages = source_cfg.get("max_pages", cfg.get("max_pages", 500))
    max_depth = source_cfg.get("max_depth", cfg.get("max_depth", 2))
    max_bytes = cfg.get("max_bytes")
    request_delay = source_cfg.get(
        "request_delay_seconds", cfg.get("request_delay_seconds", 0)
    )
    jitter_seconds = source_cfg.get("jitter_seconds", cfg.get("jitter_seconds", 0))
    include_patterns = source_cfg.get("include_patterns", [])
    exclude_patterns = source_cfg.get("exclude_patterns", cfg.get("exclude_patterns", []))
    allow_external = cfg.get("allow_external", False)
    respect_robots = source_cfg.get("respect_robots", cfg.get("respect_robots", True))
    user_agents = cfg.get("user_agents") or [cfg.get("user_agent", "RAGDocCrawler/1.0")]

    def build_headers(user_agent: str, referrer: str | None) -> dict:
        headers = {
            "User-Agent": user_agent,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
        }
        if referrer:
            headers["Referer"] = referrer
        return headers

    def matches_exclude(url: str) -> bool:
        return any(re.search(pat, url) for pat in exclude_patterns)

    robots_cache: dict[str, robotparser.RobotFileParser | None] = {}

    visited = set()
    seen_hashes = set()
    queue = deque([(url, 0, None) for url in base_urls])
    docs = []

    total_bytes = 0
    with tqdm(total=max_pages, desc=f"crawl:{name}") as pbar:
        while queue and len(docs) < max_pages:
            url, depth, referrer = queue.popleft()
            url = normalize_url(url)
            if url in visited:
                continue
            if matches_exclude(url):
                continue
            visited.add(url)

            user_agent = random.choice(user_agents)
            headers = build_headers(user_agent, referrer)

            if respect_robots:
                netloc = urlparse(url).netloc
                if netloc not in robots_cache:
                    robots_url = f"{urlparse(url).scheme}://{netloc}/robots.txt"
                    robots_cache[netloc] = load_robots_parser(robots_url, headers)
                rp = robots_cache.get(netloc)
                if rp and not rp.can_fetch(user_agent, url):
                    continue

            html = fetch(url, headers)
            if not html:
                continue

            text = extract_text(html, url)
            code_blocks = extract_code_blocks(html)
            breadcrumbs = extract_breadcrumbs(html)
            if text:
                text_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()
                if text_hash in seen_hashes:
                    continue
                seen_hashes.add(text_hash)
                if max_bytes is not None:
                    total_bytes += len(text.encode("utf-8"))
                    if total_bytes > max_bytes:
                        break
                docs.append(
                    {
                        "source": name,
                        "url": url,
                        "text": text,
                        "code_blocks": code_blocks,
                        "breadcrumbs": breadcrumbs,
                        "language": "en",
                    }
                )
                pbar.update(1)

            if request_delay or jitter_seconds:
                delay = request_delay
                if jitter_seconds:
                    delay += random.uniform(0, jitter_seconds)
                if delay:
                    time.sleep(delay)

            if depth >= max_depth:
                continue

            for link in extract_links(html, url):
                link = normalize_url(link)
                if not allow_external and not any(same_domain(link, b) for b in base_urls):
                    continue
                if include_patterns:
                    if not any(p in link for p in include_patterns):
                        continue
                if matches_exclude(link):
                    continue
                if link in visited:
                    continue
                if re.search(r"\.(png|jpg|jpeg|gif|svg|pdf|zip)$", link):
                    continue
                queue.append((link, depth + 1, url))

    return docs


def main() -> None:
    config = load_config(os.path.join("rag", "sources.yaml"))
    sources = config.get("sources", [])
    crawl_cfg = config.get("crawl", {})

    all_docs = []
    for source in sources:
        docs = crawl_source(source["name"], source["base_urls"], crawl_cfg, source)
        all_docs.extend(docs)

    out_path = os.path.join("rag", "data", "docs.jsonl")
    code_path = os.path.join("rag", "data", "code.jsonl")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        for doc in all_docs:
            f.write(json.dumps(doc, ensure_ascii=False) + "\n")

    with open(code_path, "w", encoding="utf-8") as f:
        for doc in all_docs:
            if doc.get("code_blocks"):
                f.write(
                    json.dumps(
                        {
                            "source": doc["source"],
                            "url": doc["url"],
                            "code_blocks": doc["code_blocks"],
                            "breadcrumbs": doc.get("breadcrumbs"),
                            "language": doc.get("language", "en"),
                        },
                        ensure_ascii=False,
                    )
                    + "\n"
                )

    print(f"Saved {len(all_docs)} docs to {out_path}")
    print(f"Saved code blocks to {code_path}")


if __name__ == "__main__":
    main()
