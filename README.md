# ai-bank-chat ⚡

Banking assistant RAG pipeline: GLiClass → GLiNER → SBERT → Qwen3 LLM

## Pipeline

```
                    ┌────────────────────────┐
                    │   User Query           │
                    └────────┬───────────────┘
                             │
                     ┌───────▼────────┐
                     │  Greeting?     │──→ "Hello!"
                     └───────┬────────┘
                             │ no
                     ┌───────▼────────┐
                     │  GLiClass      │  Intent (18 classes)
                     │  fine-tuned    │  e.g. nri_services, card_services
                     └───────┬────────┘
                             │
                     ┌───────▼────────┐
                     │  GLiNER        │  Entities (14 types)
                     │  fine-tuned    │  e.g. person, account_type, location
                     └───────┬────────┘
                             │
                     ┌───────▼────────┐
                     │  SBERT         │  Retrieval (topic-aware chunks)
                     │  Knowledge Base│  cos_sim ≥ 0.7 geometric grouping
                     └───────┬────────┘
                             │
                     ┌───────▼────────┐
                     │  Qwen3:0.6b    │  LLM generation
                     │  via Ollama    │  streaming + guardrails
                     └───────┬────────┘
                             │
                     ┌───────▼────────┐
                     │  Answer        │
                     └────────────────┘
```

## Models

| Model | Size | Type | Fine-tuned? |
|-------|------|------|-------------|
| GLiClass | 4.9 GB | Text classifier (18 intents) | ✅ On banking data |
| GLiNER | 4.1 GB | NER extractor (14 entities) | ✅ On banking data |
| SBERT | 88 MB | Sentence embedder (384-d) | ✅ Contrastive pairs |
| Qwen3:0.6b | 522 MB | LLM (via Ollama) | ❌ Base model |

## Setup

```bash
# Clone
git clone git@github.com:arjunyonjan/ai-bank-chat.git
cd ai-bank-chat

# Install deps
uv sync

# Run
uv run python main.py
```

## Training

```bash
uv run python training_gliclass.py   # Intent classifier
uv run python training_gliner.py     # NER model
uv run python training.py            # SBERT contrastive
```
