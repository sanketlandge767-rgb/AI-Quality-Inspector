"""Heuristic OpenCV anomaly detection. This is NOT a trained AI model."""
import cv2
import numpy as np

THRESHOLD = 50.0   # score at or above this is DEFECTIVE
DIFF_LIMIT = 30    # grey-level difference from the local background
MIN_AREA = 40      # ignore specks smaller than this (pixels)


def product_mask(gray):
    """Find the product against a plain backdrop; fall back to the whole frame."""
    h, w = gray.shape
    border = np.concatenate([gray[0], gray[-1], gray[:, 0], gray[:, -1]])
    fg = (cv2.absdiff(gray, np.full_like(gray, int(np.median(border)))) > 25).astype(np.uint8) * 255
    fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    cnts, _ = cv2.findContours(fg, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    mask = np.zeros_like(gray)
    if cnts and cv2.contourArea(max(cnts, key=cv2.contourArea)) > 0.15 * h * w:
        cv2.drawContours(mask, [max(cnts, key=cv2.contourArea)], -1, 255, -1)
    else:
        mask[:] = 255
    return cv2.erode(mask, np.ones((21, 21), np.uint8), borderType=cv2.BORDER_CONSTANT, borderValue=0)


def inspect(img):
    scale = min(1.0, 640 / max(img.shape[:2]))
    img = cv2.resize(img, None, fx=scale, fy=scale)
    gray = cv2.GaussianBlur(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), (5, 5), 0)
    mask = product_mask(gray)
    diff = cv2.absdiff(gray, cv2.medianBlur(gray, 51))
    binary = ((diff > DIFF_LIMIT) & (mask > 0)).astype(np.uint8) * 255
    binary = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    cnts, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cnts = [c for c in cnts if cv2.contourArea(c) >= MIN_AREA]

    area_pct = 100 * sum(cv2.contourArea(c) for c in cnts) / max(1, cv2.countNonZero(mask))
    score = round(min(100.0, area_pct * 250), 1)   # 0.2% anomalous area = 50
    defective = score >= THRESHOLD

    category = "None detected"
    if cnts:
        big = max(cnts, key=cv2.contourArea)
        (_, (a, b), _) = cv2.minAreaRect(big)
        if max(a, b) / max(1, min(a, b)) > 4:
            category = "Possible scratch or crack (elongated)"
        elif cv2.contourArea(big) > 600:
            category = "Possible dent or stain (patch)"
        else:
            category = "Surface irregularity"
        if not defective:
            category = "Minor marks below threshold"

    out = img.copy()
    for c in cnts:
        x, y, w, h = cv2.boundingRect(c)
        cv2.rectangle(out, (x - 4, y - 4), (x + w + 4, y + h + 4), (0, 0, 255), 2)
    result = "DEFECTIVE" if defective else "GOOD QUALITY"
    return out, result, score, category, round(area_pct, 3), len(cnts)
