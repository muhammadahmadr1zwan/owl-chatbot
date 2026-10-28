"""Uploaded / pasted text: extraction and basic usability checks. No OCR."""

from __future__ import annotations

import io
from dataclasses import dataclass

MAX_CHARS = 40_000          # per input; keeps the prompt well inside the model context
MIN_USABLE_CHARS = 20       # fewer non-space characters than this is treated as unusable

SUPPORTED_TYPES = ["txt", "pdf"]


@dataclass
class Extracted:
    text: str
    ok: bool
    message: str = ""


def extract_upload(name: str, data: bytes) -> Extracted:
    lower = name.lower()
    if lower.endswith(".txt"):
        return _from_txt(data)
    if lower.endswith(".pdf"):
        return _from_pdf(data)
    return Extracted("", False, f"{name}: unsupported file type. Upload a .txt or text-based .pdf, or paste the text.")


def _from_txt(data: bytes) -> Extracted:
    for enc in ("utf-8-sig", "cp1252"):
        try:
            text = data.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    else:
        return Extracted("", False, "The text file could not be decoded. Save it as UTF-8 or paste the text.")
    return _usable(text, "text file")


def _from_pdf(data: bytes) -> Extracted:
    try:
        from pypdf import PdfReader

        reader = PdfReader(io.BytesIO(data))
        if reader.is_encrypted:
            return Extracted("", False, "This PDF is password-protected. Upload an unlocked copy or paste the text.")
        pages = [page.extract_text() or "" for page in reader.pages]
    except Exception:
        return Extracted("", False, "This PDF could not be read. Upload a text-based PDF or .txt file, or paste the text.")
    text = "\n\n".join(p.strip() for p in pages if p.strip())
    if len("".join(text.split())) < MIN_USABLE_CHARS:
        return Extracted(
            "",
            False,
            "No usable text was found in this PDF. It may be a scanned image; OCR is not supported. "
            "Upload a text-based PDF or .txt file, or paste the text.",
        )
    return _usable(text, "PDF")


def _usable(text: str, what: str) -> Extracted:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    if len("".join(text.split())) < MIN_USABLE_CHARS:
        return Extracted(text, False, f"The {what} has almost no text. Upload a different file or paste the text.")
    return Extracted(text, True)


def problem(text: str, label: str, required: bool) -> str:
    """Why this input cannot be evaluated, or '' if it is usable."""
    stripped = "".join((text or "").split())
    if not stripped:
        return f"{label} is required." if required else ""
    if len(stripped) < MIN_USABLE_CHARS:
        return f"{label} is too short to evaluate. Paste or upload the full text."
    if len(text) > MAX_CHARS:
        return f"{label} is longer than {MAX_CHARS:,} characters. Trim it or paste only the relevant part."
    return ""
