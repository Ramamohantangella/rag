import json
from pathlib import Path

from docx import Document

import app.mcp_server as mcp_server
from app.config import Settings
from app.rag import IndexStore, RagService


def write_docx(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    document = Document()
    document.add_heading("Installation workflow", level=1)
    document.add_paragraph(text)
    document.save(path)


def test_index_tool_reads_only_project_folder_and_refreshes_existing_source(
    tmp_path: Path,
    monkeypatch,
) -> None:
    source_root = tmp_path / "knowledge_sources"
    file_path = source_root / "Insight" / "Installation" / "Guides" / "setup.docx"
    write_docx(file_path, "Select Start installation and wait for completion.")

    index = IndexStore(tmp_path / "data" / "index.json")
    monkeypatch.setattr(mcp_server, "SOURCE_ROOT", source_root)
    monkeypatch.setattr(mcp_server, "rag", RagService(Settings(data_dir=tmp_path / "data"), index))

    first = json.loads(mcp_server.index_project_documents("Insight"))
    assert first["found"] == 1
    assert first["indexed"][0]["filename"] == "Installation/Guides/setup.docx"

    result = mcp_server.rag.search("start installation", "Insight", feature="Installation")
    assert result["results"]
    assert result["results"][0]["section"] == "Installation workflow"

    write_docx(file_path, "Select Begin deployment and verify the success message.")
    second = json.loads(mcp_server.index_project_documents("Insight"))
    assert len(second["indexed"]) == 1
    assert len(index.documents()) == 1
    assert len(index.chunks()) == 1
    refreshed = mcp_server.rag.search("begin deployment", "Insight", feature="Installation")
    assert refreshed["results"]
    assert "Begin deployment" in refreshed["results"][0]["text"]


def test_index_tool_rejects_projects_outside_allowlist() -> None:
    result = json.loads(mcp_server.index_project_documents("../../Review"))
    assert result["indexed"] == 0
    assert "Insight or Review" in result["message"]
