import os
os.environ["TRANSFORMERS_VERBOSITY"] = "error"
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"
os.environ["TOKENIZERS_PARALLELISM"] = "false"

import contextlib
import logging
import pickle
import sys

logging.getLogger("sentence_transformers").setLevel(logging.ERROR)
logging.getLogger("transformers").setLevel(logging.ERROR)
logging.getLogger("huggingface_hub").setLevel(logging.ERROR)
logging.getLogger("tqdm").setLevel(logging.ERROR)

import warnings
warnings.filterwarnings("ignore")

import numpy as np

TV_DIR = "data/turbovec"
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
TOP_K = 5

_model = None
_idx = None
_meta = None

def _ensure_loaded():
    global _model, _idx, _meta
    if _model is None:
        with open(os.devnull, "w") as devnull, contextlib.redirect_stderr(devnull):
            from sentence_transformers import SentenceTransformer
            _model = SentenceTransformer(MODEL_NAME)
    if _idx is None:
        import turbovec
        _idx = turbovec.IdMapIndex.load(f"{TV_DIR}/banking_chunks.tvim")
        with open(f"{TV_DIR}/chunks_meta.pkl", "rb") as f:
            _meta = pickle.load(f)
    return _model, _idx, _meta

def search(query: str, top_k: int = TOP_K):
    model, idx, meta = _ensure_loaded()
    q_vec = model.encode([query], show_progress_bar=False)
    norm = np.linalg.norm(q_vec, axis=1, keepdims=True)
    norm[norm == 0] = 1
    q_vec = q_vec / norm

    scores, ids = idx.search(q_vec.astype(np.float32), top_k)

    results = []
    for dist, id_ in zip(scores[0], ids[0]):
        results.append({
            "id": int(id_),
            "distance": float(dist),
            "text": meta["chunks"][int(id_)],
        })
    return results

if __name__ == "__main__":
    if len(sys.argv) > 1:
        query = " ".join(sys.argv[1:])
        results = search(query)
        print(f"\n--- Top {len(results)} for: {query} ---\n")
        for r in results:
            print(f"  [id={r['id']}] L2={r['distance']:.4f}")
            text = r["text"][:200]
            print(f"      {text}...\n" if len(r["text"]) > 200 else f"      {text}\n")
    else:
        print("TurboVEC search — Ctrl+C to exit\n")
        while True:
            try:
                q = input("Query: ").strip()
                if q.lower() in ("exit", "quit", "q"):
                    break
                if not q or len(q) < 2:
                    continue
                if len(set(q.lower().replace(" ",""))) / max(len(q),1) > 0.85 and len(q) > 3:
                    print("  That doesn't look like a real question.\n")
                    continue
                vowels = sum(1 for c in q.lower() if c in "aeiou")
                if len(q) > 4 and vowels / max(len(q),1) < 0.1:
                    print("  That doesn't look like a real question.\n")
                    continue
                results = search(q)
                for r in results:
                    print(f"  [id={r['id']}] L2={r['distance']:.4f}")
                    text = r["text"][:200]
                    print(f"      {text}...\n" if len(r["text"]) > 200 else f"      {text}\n")
            except KeyboardInterrupt:
                print("\nBye!")
                break
