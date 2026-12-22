import ollama

MODEL = "qwen2.5:3b"  # change if you pulled qwen2.5:3b


def ask(prompt, as_json=False):
    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        format="json" if as_json else None,
        options={"temperature": 0, "num_ctx": 8192},
    )
    return response["message"]["content"]