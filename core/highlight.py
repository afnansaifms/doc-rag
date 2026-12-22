import re

from PIL import Image, ImageDraw


def _clean(value):
    return re.sub(r"[\W_]+", "", value).lower()


def highlight(page, reply, question):
    """Return (page with matches marked, number of matches)."""
    reply = re.sub(r"\S+\.(pdf|png|jpe?g)", " ", reply, flags=re.IGNORECASE)
    words = reply.split()
    answer = _clean(reply)
    asked = _clean(question)

    # pairs of neighbouring words, and numbers or dates, taken from the reply
    parts = [_clean(a + b) for a, b in zip(words, words[1:])]
    parts += [_clean(w) for w in words if any(c.isdigit() for c in w)]
    parts = [p for p in parts if len(p) >= 4 and p not in asked]

    layer = Image.new("RGBA", page.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    count = 0
    for text, box in page.info.get("boxes", []):
        found = _clean(text)
        whole = len(found) >= 4 and found in answer and found not in asked
        if whole or any(p in found for p in parts):
            draw.rectangle(box, fill=(255, 230, 0, 90), outline=(255, 140, 0, 255), width=3)
            count += 1
    return Image.alpha_composite(page.convert("RGBA"), layer).convert("RGB"), count