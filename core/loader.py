from pathlib import Path

import pymupdf
from PIL import Image, ImageOps


def load_pages(path):
    """Return a list of RGB images, one per page."""
    if Path(path).suffix.lower() == ".pdf":
        pages = []
        with pymupdf.open(path) as doc:
            for page in doc:
                pix = page.get_pixmap(dpi=200)
                pages.append(Image.frombytes("RGB", (pix.width, pix.height), pix.samples))
        return pages
    return [ImageOps.exif_transpose(Image.open(path)).convert("RGB")]