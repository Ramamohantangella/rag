from pathlib import Path

import pytest
from docx import Document

from app.documents import DocumentParseError, extract_text, split_text


def test_split_text_overlaps_without_losing_content() -> None:
    chunks = split_text("one two three four five six seven", chunk_size=15, overlap=4)
    assert len(chunks) > 1
    assert "one" in chunks[0]
    assert "seven" in chunks[-1]
    assert all(chunks[index + 1].split()[0] in chunks[index] for index in range(len(chunks) - 1))


def test_split_text_rejects_invalid_overlap() -> None:
    with pytest.raises(ValueError):
        split_text("content", chunk_size=5, overlap=5)


def test_extract_docx_includes_paragraphs_and_tables(tmp_path: Path) -> None:
    path = tmp_path / "guide.docx"
    document = Document()
    document.add_paragraph("Install the desktop client.")
    row = document.add_table(rows=1, cols=2).rows[0]
    row.cells[0].text = "Step 1"
    row.cells[1].text = "Sign in"
    document.save(path)

    content = extract_text(path)
    assert content[0][0] == "Document"
    all_text = "\n".join(text for _, text in content)
    assert "Install the desktop client." in all_text
    assert "Step 1 | Sign in" in all_text


def test_unsupported_file_type_is_rejected(tmp_path: Path) -> None:
    path = tmp_path / "guide.txt"
    path.write_text("Not a supported document", encoding="utf-8")
    with pytest.raises(DocumentParseError, match="Supported formats"):
        extract_text(path)


def test_legacy_doc_explains_missing_libreoffice(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    path = tmp_path / "legacy.doc"
    path.write_bytes(b"legacy document")
    monkeypatch.setattr("app.documents.shutil.which", lambda _: None)

    with pytest.raises(DocumentParseError, match="requires LibreOffice"):
        extract_text(path)
