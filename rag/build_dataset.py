import json
import os
from typing import Iterable


def chunk_text(text: str, max_tokens: int = 400) -> list[str]:
    words = text.split()
    chunks = []
    for i in range(0, len(words), max_tokens):
        chunk = " ".join(words[i : i + max_tokens])
        if chunk.strip():
            chunks.append(chunk)
    return chunks


def read_docs(path: str) -> Iterable[dict]:
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def main() -> None:
    docs_path = os.path.join("rag", "data", "docs.jsonl")
    out_path = os.path.join("data", "train.jsonl")

    if not os.path.exists(docs_path):
        raise SystemExit("docs.jsonl not found. Run rag/crawl.py first.")

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    count = 0

    with open(out_path, "w", encoding="utf-8") as out:
        for doc in read_docs(docs_path):
            for chunk in chunk_text(doc["text"]):
                item = {
                    "system": "You are an expert software engineer.",
                    "instruction": "Jelaskan dan berikan ringkasan teknis singkat dari dokumentasi berikut.",
                    "input": chunk,
                    "output": chunk,
                }
                out.write(json.dumps(item, ensure_ascii=False) + "\n")
                count += 1

    print(f"Wrote {count} samples to {out_path}")


if __name__ == "__main__":
    main()
