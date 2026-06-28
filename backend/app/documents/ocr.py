"""Optional OCR support.

OCR is used only when a PDF page has (near) no extractable text. It depends on
both `pytesseract` (Python) and the `tesseract` binary being available. Neither
is required: if either is missing we return "" plus a flag so the pipeline can
add a clear note and keep going. We NEVER hard-crash on missing OCR.
"""
from __future__ import annotations

import shutil
from dataclasses import dataclass


@dataclass
class OcrResult:
    text: str
    used_ocr: bool
    available: bool
    note: str = ""


def ocr_available() -> bool:
    """True only if pytesseract imports AND the tesseract binary is present."""
    try:
        import pytesseract  # noqa: F401
        from PIL import Image  # noqa: F401
    except Exception:
        return False
    # tesseract binary must be on PATH (or configured).
    if shutil.which("tesseract"):
        return True
    try:  # pytesseract may have an explicit cmd configured
        import pytesseract

        return bool(shutil.which(pytesseract.pytesseract.tesseract_cmd))
    except Exception:
        return False


def ocr_pixmap_png(png_bytes: bytes) -> OcrResult:
    """Run OCR on a PNG image (bytes). Degrades gracefully if unavailable."""
    if not ocr_available():
        return OcrResult(
            text="",
            used_ocr=False,
            available=False,
            note=(
                "This page looks scanned, but OCR is not available on this machine "
                "(install the 'tesseract' binary and 'pytesseract' to enable it)."
            ),
        )
    try:
        import io

        import pytesseract
        from PIL import Image

        img = Image.open(io.BytesIO(png_bytes))
        text = pytesseract.image_to_string(img)
        return OcrResult(text=text or "", used_ocr=True, available=True)
    except Exception as exc:  # never crash the pipeline on OCR failure
        return OcrResult(
            text="",
            used_ocr=False,
            available=True,
            note=f"OCR was attempted but failed: {exc}",
        )
