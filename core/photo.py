import cv2
import numpy as np

detector = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)


def extract_photo(page):
    """Return the holder's photo cropped from a page image, or None."""
    gray = cv2.cvtColor(np.array(page), cv2.COLOR_RGB2GRAY)
    faces = detector.detectMultiScale(gray, scaleFactor=1.05, minNeighbors=5, minSize=(40, 40))
    if len(faces) == 0:
        return None

    x, y, w, h = max(faces, key=lambda f: f[2] * f[3])  # largest face
    left = max(x - int(0.25 * w), 0)
    top = max(y - int(0.4 * h), 0)
    right = min(x + int(1.25 * w), page.width)
    bottom = min(y + int(1.5 * h), page.height)
    return page.crop((left, top, right, bottom))