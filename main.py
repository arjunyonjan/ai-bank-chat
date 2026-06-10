import os
import json
import torch
from gliner import GLiNER
from gliclass import GLiClassModel, ZeroShotClassificationPipeline
from transformers import AutoTokenizer
from sentence_transformers import SentenceTransformer, util
from src.llm import generate, generate_stream
from src.prompts import SYSTEM_PROMPT, build_prompt

device = "cuda" if torch.cuda.is_available() else "cpu"
MODELS_DIR = "models"

gliclass_path = f"{MODELS_DIR}/gliclass-banking"
print(f"Loading GLiClass ({'fine-tuned' if os.path.isdir(gliclass_path) else 'base'})...", flush=True)
gliclass = GLiClassModel.from_pretrained(gliclass_path if os.path.isdir(gliclass_path) else "knowledgator/gliclass-base-v3.0")
gliclass_tokenizer = AutoTokenizer.from_pretrained(gliclass_path if os.path.isdir(gliclass_path) else "knowledgator/gliclass-base-v3.0")
gliclass_pipeline = ZeroShotClassificationPipeline(
    gliclass, gliclass_tokenizer, classification_type='single-label', device=device
)

gliner_path = f"{MODELS_DIR}/gliner-banking"
print(f"Loading GLiNER ({'fine-tuned' if os.path.isdir(gliner_path) else 'base small'})...", flush=True)
gliner = GLiNER.from_pretrained(gliner_path if os.path.isdir(gliner_path) else "urchade/gliner_small")

sbert_path = f"{MODELS_DIR}/sbert-banking"
print(f"Loading SBERT ({'fine-tuned' if os.path.isdir(sbert_path) else 'base'})...", flush=True)
sbert = SentenceTransformer(sbert_path if os.path.isdir(sbert_path) else "sentence-transformers/all-MiniLM-L6-v2", device=device)

CHUNK_CACHE = "data/chunks_cache.pt"

print("Loading knowledge base...", flush=True)
if os.path.exists(CHUNK_CACHE):
    cache = torch.load(CHUNK_CACHE, weights_only=False)
    chunks = cache["chunks"]
    chunk_embeds = cache["embeds"]
    print(f"Loaded {len(chunks)} cached topic-chunks", flush=True)
else:
    with open("data/nabil_all_domains.txt") as f:
        lines = [l.strip() for l in f if l.strip()]

    line_embeds = sbert.encode(lines, convert_to_tensor=True)
    sims = util.cos_sim(line_embeds[1:], line_embeds[:-1]).diag().tolist()

    chunks = []
    current = [lines[0]]
    for i, sim in enumerate(sims):
        if sim >= 0.7:
            current.append(lines[i + 1])
        else:
            chunks.append(' '.join(current))
            current = [lines[i + 1]]
    if current:
        chunks.append(' '.join(current))

    chunk_embeds = sbert.encode(chunks, convert_to_tensor=True)
    torch.save({"chunks": chunks, "embeds": chunk_embeds}, CHUNK_CACHE)
    print(f"Built & saved {len(chunks)} topic-chunks from {len(lines)} lines", flush=True)

ALL_INTENTS = [
    "ceo_info", "chairman_info", "contact_info", "bank_history",
    "mobile_banking", "branch_info", "atm_info", "headquarters",
    "swift_code", "loan_query", "account_info", "remittance",
    "card_services", "card_loss", "account_opening", "complaint",
    "nri_services", "general"
]

ALL_ENTITY_TYPES = [
    "person", "organization", "position", "contact_type", "location",
    "amount", "currency", "account_type", "loan_type", "card_type",
    "product", "service", "requirement", "swift_code"
]

def classify_intent(query):
    results = gliclass_pipeline(query, ALL_INTENTS, threshold=0.3)[0]
    label, score = results[0]["label"], results[0]["score"]
    if score < 0.6:
        label, score = "general", 0.0
    return label, score

def extract_entities(query):
    return gliner.predict_entities(query, ALL_ENTITY_TYPES)

def retrieve(query, top_k=3):
    q_vec = sbert.encode([query], convert_to_tensor=True)
    scores = util.cos_sim(q_vec, chunk_embeds)[0]
    top_idx = scores.argsort(descending=True)[:top_k]
    return [chunks[i] for i in top_idx], [float(scores[i]) for i in top_idx]

GREETINGS = {"hi", "hello", "hey", "greetings", "good morning", "good afternoon", "good evening", "yo", "sup"}

def _is_greeting(query: str) -> bool:
    q = query.strip().lower().rstrip("?!.,")
    return bool(q) and (q in GREETINGS or q.split()[0] in GREETINGS)

def ask(query):
    intent, score = classify_intent(query)
    entities = extract_entities(query)
    if _is_greeting(query):
        return "Hello! I'm Nabil Bank's AI assistant. How can I help you today?", 0.0, intent, entities
    enriched = f"{query} [INTENT: {intent}]"
    if entities:
        enriched += f" [ENTITIES: {', '.join(e['text'] for e in entities)}]"
    ctx, conf = retrieve(enriched)
    print(f"--- Retrieved chunks ({len(ctx)}):")
    for i, (c, s) in enumerate(zip(ctx, conf), 1):
        print(f"  [{i}] score={s:.3f} | {c[:120]}...")
    prompt = build_prompt(query, ctx, intent, entities)
    print(f"--- PROMPT:{prompt}")
    print(f"Bot [{intent} | {conf[0]:.2f}]: ", end="", flush=True)
    tokens = []
    for token in generate_stream(prompt, system=SYSTEM_PROMPT):
        print(token, end="", flush=True)
        tokens.append(token)
    answer = "".join(tokens)
    print()
    return answer, conf[0], intent, entities

if __name__ == "__main__":
    print("\nai-gli-bank — GLi experiment (Ctrl+C to exit)")
    while True:
        try:
            q = input("\nYou: ")
            if q.lower() in ("exit", "quit", "q"):
                break
            answer, conf, intent, entities = ask(q)
            if entities:
                print(f"     Entities: {entities}")
        except KeyboardInterrupt:
            print("\nBye!")
            break
