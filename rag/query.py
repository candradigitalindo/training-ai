import json
import os

import faiss  # type: ignore
import numpy as np  # type: ignore
from sentence_transformers import SentenceTransformer  # type: ignore


def load_metadata(path: str) -> list[dict]:
    data = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                data.append(json.loads(line))
    return data


def main() -> None:
    index_path = os.path.join("rag", "index", "faiss.index")
    meta_path = os.path.join("rag", "index", "metadata.jsonl")
    if not os.path.exists(index_path):
        raise SystemExit("Index not found. Run rag/index.py first.")

    query = input("Query: ").strip()
    model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    index = faiss.read_index(index_path)
    metadata = load_metadata(meta_path)

    query_emb = model.encode([query], normalize_embeddings=True).astype("float32")
    scores, ids = index.search(query_emb, 5)

    for score, idx in zip(scores[0], ids[0]):
        item = metadata[idx]
        print(f"Score: {score:.4f}")
        print(f"Source: {item['source']}")
        print(f"URL: {item['url']}")
        print("-")


if __name__ == "__main__":
    main()
