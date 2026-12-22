import numpy as np
import ollama

from core.llm import ask


def chunk(text, size=12, overlap=3):
    lines = text.splitlines()
    return ["\n".join(lines[i:i + size]) for i in range(0, len(lines), size - overlap)]


def embed(texts):
    vectors = np.array(ollama.embed(model="nomic-embed-text", input=texts)["embeddings"])
    return vectors / np.linalg.norm(vectors, axis=1, keepdims=True)


def answer(question, docs, k=6):
    """docs is a dict of {file name: OCR text}."""
    chunks = [f"[{name}]\n{part}" for name, text in docs.items() for part in chunk(text)]
    if not chunks:
        return "Attach a readable document first."

    scores = embed(chunks) @ embed([question])[0]
    context = "\n\n".join(chunks[i] for i in np.argsort(scores)[::-1][:k])

    return ask(
        "Answer only from the context and name the source file. "
        "Copy names, numbers and dates exactly as written. "
        "If it isn't there, say so.\n\n"
        f"CONTEXT:\n{context}\n\nQUESTION: {question}"
    )