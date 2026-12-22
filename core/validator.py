import re


def _clean(value):
    return re.sub(r"[\W_]+", "", str(value)).lower()


def unverified(data, text):
    """Return fields whose value does not appear in the OCR text."""
    source = _clean(text)
    return [
        key for key, value in data.get("fields", {}).items()
        if value is not None and _clean(value) not in source
    ]