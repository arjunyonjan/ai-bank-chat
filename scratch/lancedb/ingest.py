"""
Run from project root:
    uv run python scratch/lancedb/ingest.py

Reads data/nabil_all_domains.txt, chunks by cosine ≥ 0.7,
embeds with SBERT, stores in data/lancedb/banking_chunks.
"""

import os
import lancedb
import numpy as np
from sentence_transformers import SentenceTransformer, util

DATA_DIR = "data"
DB_URI = f"{DATA_DIR}/lancedb"
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
THRESHOLD = 0.7

if __name__ == "__main__":
    print(f"Loading SBERT ({MODEL_NAME})...")
    model = SentenceTransformer(MODEL_NAME)

    with open(f"{DATA_DIR}/nabil_all_domains.txt") as f:
        lines = [l.strip() for l in f if l.strip()]
    print(f"Read {len(lines)} lines")

    line_embeds = model.encode(lines, convert_to_tensor=True)
    sims = util.cos_sim(line_embeds[1:], line_embeds[:-1]).diag().tolist()

    chunks = []
    current = [lines[0]]
    for i, sim in enumerate(sims):
        if sim >= THRESHOLD:
            current.append(lines[i + 1])
        else:
            chunks.append(" ".join(current))
            current = [lines[i + 1]]
    if current:
        chunks.append(" ".join(current))
    print(f"Chunked into {len(chunks)} segments (cos ≥ {THRESHOLD})")

    chunk_embeds = model.encode(chunks)
    print(f"Embedded: {chunk_embeds.shape}")

    os.makedirs(DB_URI, exist_ok=True)
    db = lancedb.connect(DB_URI)

    data = [
        {"vector": emb, "text": chunk, "id": idx}
        for idx, (chunk, emb) in enumerate(zip(chunks, chunk_embeds))
    ]
    table = db.create_table("banking_chunks", data, mode="overwrite")
    print(f"Ingested {table.count_rows()} rows into {DB_URI}")
