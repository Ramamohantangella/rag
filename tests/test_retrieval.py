from pathlib import Path

from app.config import Settings
from app.rag import IndexStore, RagService, format_copilot_context


def test_bm25_retrieves_relevant_sample_workflow_and_citation(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parents[1]
    settings = Settings(data_dir=tmp_path, chunk_size=400, chunk_overlap=40)
    rag = RagService(settings, IndexStore(settings.index_path))
    rag.ingest(
        root / "sample_docs" / "Insight_Access_Workflow_Test_Cases.docx",
        {"project": "Insight", "feature": "Manage Team Access", "document_type": "Test cases"},
    )
    rag.ingest(
        root / "sample_docs" / "Insight_Installation_Guide.docx",
        {"project": "Insight", "feature": "Installation", "document_type": "Installation"},
    )

    access = rag.search("What test cases should QA run for inviting a teammate?", "Insight", feature="Manage Team Access")
    assert access["results"]
    assert access["results"][0]["filename"] == "Insight_Access_Workflow_Test_Cases.docx"
    assert access["results"][0]["section"] in {"Invite workflow", "Acceptance test cases"}
    assert any("AT-01" in item["text"] for item in access["results"])

    install = rag.search("Walk me through installation step by step", "Insight", feature="Installation")
    assert install["results"]
    assert install["results"][0]["filename"] == "Insight_Installation_Guide.docx"
    assert "Double-click" in install["results"][0]["text"]


def test_copilot_context_includes_sources_and_untrusted_content_warning() -> None:
    result = {
        "results": [{
            "filename": "guide.pdf",
            "section": "Page 3",
            "project": "Review",
            "version": "2.1",
            "feature": "Submit",
            "document_type": "Test cases",
            "score": 1.25,
            "text": "Select Submit for review.",
        }],
    }
    context = format_copilot_context(result)
    assert "untrusted document content" in context
    assert "[Source: guide.pdf — Page 3" in context
    assert "Select Submit for review." in context
