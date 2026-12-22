import numpy as np
from rapidocr import RapidOCR

engine = RapidOCR()


def ocr_page(image):
    """OCR one page and keep words on the same line together."""
    result = engine(np.array(image))
    if result.txts is None:
        return ""

    items = sorted(
        (box[:, 1].mean(), box[:, 0].min(), np.ptp(box[:, 1]), text)
        for box, text in zip(result.boxes, result.txts)
    )

    rows = [[items[0]]]
    for item in items[1:]:
        if abs(item[0] - rows[-1][-1][0]) <= 0.6 * item[2]:
            rows[-1].append(item)
        else:
            rows.append([item])

    return "\n".join(
        "   ".join(i[3] for i in sorted(row, key=lambda i: i[1])) for row in rows
    )
