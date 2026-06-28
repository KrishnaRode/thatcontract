"""Text extraction from PDF / DOCX / TXT.

PDF: PyMuPDF (fitz) primary, pdfplumber fallback per-page. If a page yields ~no
text we flag it as needing OCR and try the optional OCR path.

Returns an ExtractResult with the joined text, page count, and notes.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from . import ocr as ocr_mod

# A page with fewer than this many non-whitespace chars is "empty" -> maybe scanned.
_MIN_PAGE_CHARS = 15


@dataclass
class ExtractResult:
    text: str
    pageCount: int
    notes: list[str] = field(default_factory=list)
    usedOcr: bool = False
    needsOcr: bool = False


def _ext(file_name: str) -> str:
    return Path(file_name).suffix.lower().lstrip(".")


# --------------------------------------------------------------------------
def extract_txt(data: bytes) -> ExtractResult:
    for enc in ("utf-8", "utf-16", "latin-1"):
        try:
            text = data.decode(enc)
            break
        except Exception:
            continue
    else:  # pragma: no cover
        text = data.decode("utf-8", errors="replace")
    # Rough page estimate for a plain-text file.
    pages = max(1, len(text) // 3000)
    return ExtractResult(text=text, pageCount=pages)


# --------------------------------------------------------------------------
def extract_docx(data: bytes) -> ExtractResult:
    import io

    from docx import Document

    doc = Document(io.BytesIO(data))
    parts: list[str] = []
    for para in doc.paragraphs:
        if para.text:
            parts.append(para.text)
    # Tables can hold key terms.
    for table in doc.tables:
        for row in table.rows:
            cells = [c.text.strip() for c in row.cells if c.text.strip()]
            if cells:
                parts.append(" | ".join(cells))
    text = "\n".join(parts)
    pages = max(1, len(text) // 3000)
    return ExtractResult(text=text, pageCount=pages)


# --------------------------------------------------------------------------
def _extract_pdf_pdfplumber(data: bytes) -> tuple[list[str], int]:
    import io

    import pdfplumber

    pages_text: list[str] = []
    with pdfplumber.open(io.BytesIO(data)) as pdf:
        for page in pdf.pages:
            pages_text.append(page.extract_text() or "")
    return pages_text, len(pages_text)


def extract_pdf(data: bytes) -> ExtractResult:
    notes: list[str] = []
    pages_text: list[str] = []
    page_count = 0
    fitz_ok = True

    try:
        import fitz  # PyMuPDF

        doc = fitz.open(stream=data, filetype="pdf")
        page_count = doc.page_count
        scanned_pages: list[int] = []
        used_ocr = False
        for i, page in enumerate(doc):
            txt = page.get_text("text") or ""
            if len(txt.strip()) < _MIN_PAGE_CHARS:
                # Possibly scanned. Try OCR (optional, graceful).
                try:
                    pix = page.get_pixmap(dpi=200)
                    png = pix.tobytes("png")
                    result = ocr_mod.ocr_pixmap_png(png)
                    if result.used_ocr and result.text.strip():
                        txt = result.text
                        used_ocr = True
                    else:
                        scanned_pages.append(i + 1)
                        if result.note and result.note not in notes:
                            notes.append(result.note)
                except Exception:
                    scanned_pages.append(i + 1)
            pages_text.append(txt)
        doc.close()
        if scanned_pages:
            notes.append(
                f"{len(scanned_pages)} page(s) appear to be scanned images with "
                "little extractable text; analysis of those pages may be limited."
            )
        result = ExtractResult(
            text="\n\n".join(pages_text),
            pageCount=page_count or len(pages_text),
            notes=notes,
            usedOcr=used_ocr,
            needsOcr=bool(scanned_pages),
        )
        if result.text.strip():
            return result
        # else fall through to pdfplumber
        fitz_ok = False
    except Exception as exc:
        fitz_ok = False
        notes.append(f"PyMuPDF extraction failed ({exc}); trying pdfplumber.")

    # Fallback: pdfplumber
    try:
        pages_text, page_count = _extract_pdf_pdfplumber(data)
        text = "\n\n".join(pages_text)
        needs_ocr = all(len(p.strip()) < _MIN_PAGE_CHARS for p in pages_text) if pages_text else False
        if needs_ocr:
            notes.append(
                "No extractable text found; the document may be a scanned image. "
                "Install OCR (tesseract) to read scanned PDFs."
            )
        return ExtractResult(
            text=text,
            pageCount=page_count or 1,
            notes=notes,
            needsOcr=needs_ocr,
        )
    except Exception as exc:
        if fitz_ok:  # pragma: no cover - both failed
            pass
        notes.append(f"PDF extraction failed: {exc}")
        return ExtractResult(text="", pageCount=page_count or 1, notes=notes, needsOcr=True)


# --------------------------------------------------------------------------
def extract(file_name: str, data: bytes) -> ExtractResult:
    """Dispatch on extension. Unknown types are treated as text."""
    ext = _ext(file_name)
    if ext == "pdf":
        return extract_pdf(data)
    if ext in {"docx"}:
        return extract_docx(data)
    if ext in {"doc"}:
        # Legacy .doc is not supported by python-docx; treat as text best-effort.
        res = extract_txt(data)
        res.notes.append(
            "Legacy .doc format detected — for best results convert to .docx or PDF."
        )
        return res
    # txt / md / anything else
    return extract_txt(data)
