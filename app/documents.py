from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

from docx import Document as DocxDocument
from pypdf import PdfReader

SUPPORTED_EXTENSIONS = {".pdf", ".doc", ".docx"}


class DocumentParseError(ValueError):
    pass


def extract_text(path: Path) -> list[tuple[str, str]]:
    """Return (section/page label, text) pairs, preserving PDF page boundaries."""
    extension = path.suffix.lower()
    if extension == ".pdf":
        try:
            reader = PdfReader(str(path))
            pages = [(f"Page {number}", page.extract_text() or "") for number, page in enumerate(reader.pages, 1)]
        except Exception as exc:
            raise DocumentParseError(f"Could not read PDF: {exc}") from exc
        return [(label, text) for label, text in pages if text.strip()]

    if extension == ".docx":
        try:
            document = DocxDocument(str(path))
            sections: list[tuple[str, list[str]]] = []
            current_heading = "Document"
            current_paragraphs: list[str] = []

            def save_section() -> None:
                if current_paragraphs:
                    sections.append((current_heading, current_paragraphs.copy()))
                    current_paragraphs.clear()

            for paragraph in document.paragraphs:
                text = paragraph.text.strip()
                if not text:
                    continue
                if paragraph.style.name.startswith("Heading"):
                    save_section()
                    current_heading = text
                else:
                    current_paragraphs.append(text)
            save_section()

            for table in document.tables:
                for row in table.rows:
                    values = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                    if values:
                        current_paragraphs.append(" | ".join(values))
            save_section()
        except Exception as exc:
            raise DocumentParseError(f"Could not read DOCX: {exc}") from exc
        return [(heading, "\n".join(paragraphs)) for heading, paragraphs in sections]

    if extension == ".doc":
        return _extract_legacy_doc(path)

    raise DocumentParseError("Supported formats are PDF, DOC, and DOCX.")


def _extract_legacy_doc(path: Path) -> list[tuple[str, str]]:
    """Convert legacy binary DOC via LibreOffice; never invoke a shell."""
    converter = shutil.which("soffice") or shutil.which("libreoffice")
    if not converter:
        raise DocumentParseError(
            "Legacy .doc conversion requires LibreOffice. Install it and ensure 'soffice' or 'libreoffice' "
            "is on PATH, or convert this file to .docx."
        )
    try:
        with tempfile.TemporaryDirectory(prefix="rag-doc-") as temp_dir:
            result = subprocess.run(
                [converter, "--headless", "--convert-to", "txt:Text", "--outdir", temp_dir, str(path)],
                check=False,
                capture_output=True,
                text=True,
                timeout=60,
            )
            converted = Path(temp_dir) / f"{path.stem}.txt"
            if result.returncode != 0 or not converted.exists():
                detail = result.stderr.strip() or result.stdout.strip() or "conversion did not produce text"
                raise DocumentParseError(f"Could not convert DOC file: {detail}")
            text = converted.read_text(encoding="utf-8", errors="replace").strip()
            return [("Document", text)] if text else []
    except FileNotFoundError as exc:
        raise DocumentParseError(
            "Legacy .doc conversion requires LibreOffice. Install it and ensure 'soffice' or 'libreoffice' "
            "is on PATH, "
            "or convert this file to .docx."
        ) from exc
    except subprocess.TimeoutExpired as exc:
        raise DocumentParseError("Legacy DOC conversion timed out after 60 seconds.") from exc


def split_text(text: str, chunk_size: int, overlap: int) -> list[str]:
    if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("Chunk size must be positive and overlap must be smaller than chunk size.")
    normalized = " ".join(text.split())
    chunks: list[str] = []
    start = 0
    while start < len(normalized):
        end = min(start + chunk_size, len(normalized))
        if end < len(normalized):
            boundary = normalized.rfind(" ", start + chunk_size // 2, end)
            if boundary > start:
                end = boundary
        chunk = normalized[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end >= len(normalized):
            break
        start = max(start + 1, end - overlap)
    return chunks
