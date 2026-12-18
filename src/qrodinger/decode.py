"""Decode rendered codes with OpenCV — the verification step of every
render. One implementation for the CLI, the Eigenstate pilot (strict
mode) and the Book builder/reader."""

import io

import numpy as np


def decode_array(arr, strict=False):
    """Decode a BGR image array; return the text or None.

    ``strict=True`` uses cv2.QRCodeDetector only (the pilot's strict
    check). Otherwise the Aruco-based detector is tried as a fallback:
    it is noticeably better on very dense (high-version) codes, which
    embedded-photo and Book payloads produce.
    """
    import cv2

    if arr is None:
        return None
    detectors = [cv2.QRCodeDetector]
    if not strict:
        detectors.append(cv2.QRCodeDetectorAruco)
    for make in detectors:
        try:
            text, _, _ = make().detectAndDecode(arr)
        except cv2.error:
            text = ""
        if text:
            return text
    return None


def decode_png(img, strict=False):
    """Decode a PIL image (round-tripped through PNG bytes)."""
    import cv2

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    arr = cv2.imdecode(np.frombuffer(buf.getvalue(), dtype=np.uint8), cv2.IMREAD_COLOR)
    return decode_array(arr, strict=strict)


def normalise(text):
    """Compare payloads independent of CRLF vs LF and edge whitespace."""
    return text.replace("\r\n", "\n").strip() if text else None
