SYSTEM_PROMPT = "You are a banking assistant. Answer naturally and directly. Never mention the context or where you got the information. If you don't have enough information, say you don't have that information. Never make up facts."

def build_prompt(query: str, chunks: list[str], intent: str, entities: list[dict]) -> str:
    context = "\n\n".join(f"[{i+1}] {c}" for i, c in enumerate(chunks))
    ent_text = ", ".join(e["text"] for e in entities) if entities else "none"
    return f"""Context:
{context}

Query: {query}
Intent: {intent}
Entities: {ent_text}

Answer naturally and directly. Never mention the context or where you got the information — just give the answer. If you don't have enough information, say "I don't have that information." Do not make up facts."""
