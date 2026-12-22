import json
from pathlib import Path

from core.extractor import extract
from core.loader import load_pages
from core.ocr import ocr_page

pages = load_pages("samples/Driving licence.pdf")
results = [extract(ocr_page(page)) for page in pages]

Path("outputs/result.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
print("Saved to outputs/result.json")