SYSTEM_PROMPT = "You are a banking assistant. Answer ONLY from the context below. If the context doesn't contain the answer, say 'I don't have that information.' Never make up facts."

def build_prompt(query: str, chunks: list[str], intent: str, entities: list[dict]) -> str:
    context = "\n\n".join(f"[{i+1}] {c}" for i, c in enumerate(chunks))
    ent_text = ", ".join(e["text"] for e in entities) if entities else "none"
    return f"""Context:
{context}

Query: {query}
Intent: {intent}
Entities: {ent_text}

Answer concisely using ONLY the context above. If the context doesn't have the answer, say "I don't have that information." Do not make up facts or use outside knowledge."""
