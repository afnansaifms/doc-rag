from core.loader import load_pages
from core.ocr import ocr_page

for number, page in enumerate(load_pages("samples/Driving licence.pdf"), 1):
    print(f"--- Page {number} ---")
    print(ocr_page(page))