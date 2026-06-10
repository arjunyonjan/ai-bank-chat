import json
import os

import torch
from sentence_transformers import InputExample, SentenceTransformer, losses
from torch.utils.data import DataLoader

MODELS_DIR = "models"
device = "cuda" if torch.cuda.is_available() else "cpu"

# SBERT: build enriched contrastive pairs
print("Loading SBERT...")
sbert = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", device=device)

train_examples = []
with open("data/training_data.jsonl") as f:
    for line in f:
        item = json.loads(line)
        q = item["query"]
        intent = item["intent"]
        enriched = q + f" [INTENT: {intent}]"
        entities = item.get("entities", [])
        if entities:
            enriched += " [ENTITIES: " + ", ".join(e["text"] for e in entities) + "]"
        train_examples.append(InputExample(texts=[q, enriched]))

print(f"Training SBERT with {len(train_examples)} contrastive pairs...")
dataloader = DataLoader(train_examples, batch_size=16, shuffle=True)
loss = losses.MultipleNegativesRankingLoss(sbert)
sbert.fit(train_objectives=[(dataloader, loss)], epochs=5, show_progress_bar=True)

os.makedirs(MODELS_DIR, exist_ok=True)
sbert.save(f"{MODELS_DIR}/sbert-banking")
print(f"✅ SBERT saved to {MODELS_DIR}/sbert-banking/")
