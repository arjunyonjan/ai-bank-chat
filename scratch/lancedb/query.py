"""
Run from project root:
    uv run python scratch/lancedb/query.py

Searches LanceDB banking_chunks table with ANN + cosine.
Pass query as arg or via stdin.
"""

import sys
import lancedb
import numpy as np
from sentence_transformers import SentenceTransformer

DB_URI = "data/lancedb"
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
TOP_K = 5


def search(query: str, top_k: int = TOP_K):
    model = SentenceTransformer(MODEL_NAME)
    q_vec = model.encode([query])[0]

    db = lancedb.connect(DB_URI)
    table = db.open_table("banking_chunks")

    results = (
        table.search(q_vec)
        .metric("cosine")
        .limit(top_k)
        .to_list()
    )
    return results


if __name__ == "__main__":
    query = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else input("Query: ")
    results = search(query)

    print(f"\n--- Top {len(results)} for: {query} ---\n")
    for r in results:
        print(f"  [{r['id']}] distance={r['_distance']:.4f}")
        text = r["text"][:200]
        print(f"      {text}...\n" if len(r["text"]) > 200 else f"      {text}\n")
