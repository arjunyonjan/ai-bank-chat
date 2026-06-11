"""
Run from project root:
    uv run python scratch/lancedb/query.py

Searches LanceDB banking_chunks table with ANN + cosine.
Pass query as arg or via stdin.
"""

import os
os.environ.update({'TRANSFORMERS_VERBOSITY':'error','HF_HUB_DISABLE_SYMLINKS_WARNING':'1','TOKENIZERS_PARALLELISM':'false'})

import sys
import warnings, logging
warnings.filterwarnings('ignore')
for mod in ['sentence_transformers','transformers','huggingface_hub','tqdm']:
    logging.getLogger(mod).setLevel(logging.ERROR)

import lancedb
import numpy as np
import requests
from sentence_transformers import SentenceTransformer

DB_URI = "data/lancedb"
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
TOP_K = 3

_model = None
_db = None
_table = None

def _ensure_loaded():
    global _model, _db, _table
    if _model is None:
        _model = SentenceTransformer(MODEL_NAME)
    if _db is None:
        _db = lancedb.connect(DB_URI)
    if _table is None:
        _table = _db.open_table("banking_chunks")
    return _model, _table


def search(query: str, top_k: int = TOP_K):
    model, table = _ensure_loaded()
    q_vec = model.encode([query])[0]
    results = (
        table.search(q_vec)
        .metric("cosine")
        .limit(top_k)
        .to_list()
    )
    return results


def answer(query: str, chunks: list[str]):
    ctx = "\n\n".join(f"[{i+1}] {c}" for i, c in enumerate(chunks))
    prompt = f"""Context:
{ctx}

Query: {query}

Answer naturally and directly. Never mention the context or where you got the information — just give the answer. If you don't have enough information, say "I don't have that information." Do not make up facts."""
    try:
        resp = requests.post("http://localhost:11434/api/generate",
            json={"model": "qwen3:0.6b", "prompt": prompt, "stream": False}, timeout=15)
        return resp.json()["response"]
    except Exception:
        return None


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] not in ("--llm", "-l"):
        query = " ".join(sys.argv[1:])
        results = search(query)
        print(f"\n--- Top {len(results)} for: {query} ---\n")
        for r in results:
            print(f"  [{r['id']}] dist={r['_distance']:.4f}")
            text = r["text"][:200]
            print(f"      {text}...\n" if len(r["text"]) > 200 else f"      {text}\n")
    else:
        use_llm = "--llm" in sys.argv or "-l" in sys.argv
        print("LanceDB search — Ctrl+C to exit" + (" (+ Qwen3 answers)" if use_llm else ""))
        print()
        while True:
            try:
                q = input("Query: ").strip()
                if q.lower() in ("exit", "quit", "q"):
                    break
                if not q:
                    continue
                if len(q) < 2:
                    print("  Please enter a longer question.\n")
                    continue
                if len(set(q.lower().replace(" ",""))) / max(len(q),1) > 0.85 and len(q) > 3:
                    print("  That doesn't look like a real question.\n")
                    continue
                vowels = sum(1 for c in q.lower() if c in "aeiou")
                if len(q) > 4 and vowels / max(len(q),1) < 0.1:
                    print("  That doesn't look like a real question.\n")
                    continue
                results = search(q)
                chunks = [r["text"] for r in results]
                print(f"  Top {len(results)}:")
                for r in results:
                    print(f"    [{r['id']}] dist={r['_distance']:.4f} | {r['text'][:90]}")
                if use_llm:
                    ans = answer(q, chunks)
                    if ans:
                        print(f"  > {ans}")
                print()
            except KeyboardInterrupt:
                print("\nBye!")
                break
