import json
import os
from typing import Iterable

import faiss  # type: ignore
import numpy as np  # type: ignore
from sentence_transformers import SentenceTransformer  # type: ignore
from tqdm import tqdm  # type: ignore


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
    if not os.path.exists(docs_path):
        raise SystemExit("docs.jsonl not found. Run rag/crawl.py first.")

    model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    vectors = []
    metadata = []

    for doc in tqdm(read_docs(docs_path), desc="chunk"):
        for chunk in chunk_text(doc["text"]):
            vectors.append(chunk)
            metadata.append({"source": doc["source"], "url": doc["url"]})

    embeddings = model.encode(vectors, show_progress_bar=True, normalize_embeddings=True)
    embeddings = np.asarray(embeddings, dtype="float32")

    index = faiss.IndexFlatIP(embeddings.shape[1])
    index.add(embeddings)

    os.makedirs(os.path.join("rag", "index"), exist_ok=True)
    faiss.write_index(index, os.path.join("rag", "index", "faiss.index"))
    with open(os.path.join("rag", "index", "metadata.jsonl"), "w", encoding="utf-8") as f:
        for item in metadata:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")

    print(f"Indexed {len(metadata)} chunks")


if __name__ == "__main__":
    main()
