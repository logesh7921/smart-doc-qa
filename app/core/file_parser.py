import csv
import io
from pathlib import Path

import pdfplumber
from docx import Document


def parse_file(file_path: str, file_content: bytes, filename: str) -> str:
    """Parse uploaded file and extract text based on file type."""
    suffix = Path(filename).suffix.lower()

    parsers = {
        ".pdf": _parse_pdf,
        ".docx": _parse_docx,
        ".txt": _parse_txt,
        ".csv": _parse_csv,
    }

    parser = parsers.get(suffix)
    if not parser:
        raise ValueError(
            f"Unsupported file type: {suffix}. "
            f"Supported: {', '.join(parsers.keys())}"
        )

    return parser(file_content)


def _parse_pdf(content: bytes) -> str:
    """Extract text from PDF using pdfplumber."""
    text_parts = []
    with pdfplumber.open(io.BytesIO(content)) as pdf:
        for i, page in enumerate(pdf.pages):
            page_text = page.extract_text()
            if page_text:
                text_parts.append(f"[Page {i + 1}]\n{page_text}")
    return "\n\n".join(text_parts)


def _parse_docx(content: bytes) -> str:
    """Extract text from DOCX files."""
    doc = Document(io.BytesIO(content))
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
    return "\n\n".join(paragraphs)


def _parse_txt(content: bytes) -> str:
    """Extract text from plain text files."""
    return content.decode("utf-8", errors="replace")


def _parse_csv(content: bytes) -> str:
    """Convert CSV to readable text format."""
    text_content = content.decode("utf-8", errors="replace")
    reader = csv.reader(io.StringIO(text_content))

    rows = list(reader)
    if not rows:
        return ""

    headers = rows[0]
    text_parts = [f"Columns: {', '.join(headers)}\n"]

    for i, row in enumerate(rows[1:], start=1):
        row_text = " | ".join(
            f"{headers[j]}: {val}" for j, val in enumerate(row) if j < len(headers)
        )
        text_parts.append(f"Row {i}: {row_text}")

    return "\n".join(text_parts)
