import json
import re

from core.llm import ask
from core.validator import unverified

PROMPT = """Read this OCR text and return compact JSON with:
- "document_type"
- "fields": important labels and values, with snake_case keys
Rules:
- A value is usually beside its label or on the line below it.
- A person's name contains no digits.
- If a field is blank on the document, use null. Never reuse another field's value.

TEXT:
"""

LABELS = {
    "name_of_father": r"name\s*of\s*father|legal\s*guardian",
    "name_of_mother": r"name\s*of\s*mother",
    "name_of_spouse": r"name\s*of\s*spouse",
}
STOP = r"name|address|passport|file\s*no|date|place|guardian|spouse"


def value_below(lines, pattern):
    """The name printed just below a label, or None if it is blank."""
    for i, line in enumerate(lines):
        if re.search(pattern, line, re.IGNORECASE):
            for candidate in lines[i + 1:i + 3]:
                if re.search(STOP, candidate, re.IGNORECASE):
                    return None
                if re.fullmatch(r"[A-Z][A-Z .]{2,}", candidate):
                    return candidate
    return None


def extract(text):
    data = json.loads(ask(PROMPT + text, as_json=True))
    fields = data.get("fields", {})
    lines = [line.strip() for line in text.splitlines() if line.strip()]

    # replace the model's guesses for relatives with what is under each label
    if any(re.search(p, text, re.IGNORECASE) for p in LABELS.values()):
        for key in list(fields):
            if any(word in key.lower() for word in ("father", "mother", "spouse")):
                del fields[key]
        for key, pattern in LABELS.items():
            fields[key] = value_below(lines, pattern)

    rejected = []
    for key, value in fields.items():
        if "name" in key.lower() and value and re.search(r"\d", str(value)):
            fields[key] = None
            rejected.append(key)

    data["fields"] = fields
    data["needs_review"] = unverified(data, text) + rejected
    return data