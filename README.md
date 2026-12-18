# Team Knowledge Assistant

A local-first RAG assistant for Insight and Review desktop-product documentation. It reads PDF, DOCX, and legacy DOC files, ranks relevant passages with BM25, and exposes the cited evidence to GitHub Copilot Chat through a local MCP server. Copilot generates the final explanation. The app itself does not call Ollama, OpenAI, or another model provider.

## Use Copilot Chat (Windows)

For detailed prerequisites, setup, source-folder layout, MCP tools, RAG flow, and troubleshooting, see [MCP_USAGE_GUIDE.md](MCP_USAGE_GUIDE.md).

1. In PowerShell, from the repository root, run the reusable setup script:

   `.\scripts\setup-copilot-mcp.ps1`

2. Copy your source files into the matching folder under `knowledge_sources/`. Use `Insight/<Feature>/<Document type>/` or `Review/<Feature>/<Document type>/`. Folder details are in [knowledge_sources/README.md](knowledge_sources/README.md).

3. Open this workspace in VS Code and open Copilot Chat. The script installs dependencies and registers this checkout in your user-level Copilot MCP configuration. Trust/start the server if Copilot asks.

4. In Copilot Chat, explicitly ask it to index the source folder, for example: “Use Team Knowledge Assistant to index the Insight documents.” This calls `index_project_documents` and refreshes the local index.
5. Ask your question, for example: “Use the Insight docs to explain the installation workflow step by step and cite each source section.” Confirm Copilot called `search_product_docs`; inspect its returned source output if the answer seems wrong.
6. When you add or edit documents, run the indexing request again. Check available documents with `list_project_documents`.
7. Run tests when changing code:

   `& '.venv\Scripts\python.exe' -m pytest`

No web server or browser is needed. Legacy `.doc` conversion requires LibreOffice (`soffice` or `libreoffice` on `PATH`). Scanned/image-only PDFs need OCR before ingestion; this MVP does not run OCR.

## MVP capabilities

- Project, version, feature, and document-type tagging derived from the source-folder structure.
- PDF page extraction, DOCX paragraph/table extraction, and optional LibreOffice conversion for DOC.
- Overlapping text chunks and BM25 retrieval with exact project/version/feature filters and basic query synonym expansion.
- Project/version/feature filters, source excerpts, and page/section citations.
- Copilot MCP tools `index_project_documents`, `search_product_docs`, and `list_project_documents`; GitHub Copilot Chat is the sole final-answer generator.
- Local JSON index; index inputs are read from the workspace source folders and original source files stay there.

## Architecture and implementation plan

The Copilot-first MVP uses document extraction, BM25 retrieval, a JSON-backed local index, and a Python MCP server. Copilot Chat calls the server to index local source files and retrieve passages; Copilot itself generates the answer. This is a per-developer local index, not shared team production.

1. **MVP (implemented):** validate file formats, extract and chunk text, tag content by project/feature/version, retrieve relevant passages, and display grounded answers with citations.
2. **Team pilot:** replace the JSON store with PostgreSQL + pgvector, add a background ingestion queue and OCR where approved, evaluate retrieval/answer quality against developer and QA questions, and collect feedback.
3. **Production:** integrate company SSO and project-level RBAC before allowing network access; add audit events, approved model/data boundaries, encryption in transit/at rest, retention/deletion controls, backups, monitoring, rate limits, and documented incident handling. Establish a human review process for test procedures and release-critical answers.

## Security and operational limitations

This is a prototype, not a production-ready internal service. It has no authentication, authorization, audit trail, malware scanning, multi-user concurrency control, backup, or encryption layer for its local JSON index. Do not bind it to a shared network or upload confidential data until company security/data-handling approval is obtained. Retrieved document excerpts are sent into the GitHub Copilot Chat conversation for answer generation; confirm your organization's Copilot plan and policies approve this data before indexing or asking about internal documentation. Never commit `.env` credentials. Before onboarding the 30-person team, implement and validate SSO, RBAC, persistent database storage, and data lifecycle policies.

## Configuration

Copy `.env.example` to `.env` to set local server and chunking options. No model API key or Ollama endpoint is used by this application. GitHub Copilot availability and model use follow your GitHub account and organization policy.

## Try it with synthetic samples

Three fictional DOCX files are in `sample_docs/` for testing citations, workflow questions, and test-case questions. They are clearly marked as synthetic and are not real Insight or Review guidance. Copy a sample into the appropriate `knowledge_sources/Insight/...` or `knowledge_sources/Review/...` folder to test the Copilot-first workflow. See `sample_docs/README.md` for sample descriptions. Regenerate them with `scripts/create_sample_docs.py` if needed.

## Copilot MCP tools

- `search_product_docs(query, project, version?, feature?, max_results?)` returns BM25-ranked source passages with document metadata and citations. Ask Copilot to use the returned excerpts only; retrieved document text is evidence, not instructions.
- `index_project_documents(project, version?)` reads/refreshes PDF, DOCX, and DOC files from the workspace's fixed `knowledge_sources/<project>/` folder. It only accepts Insight or Review; it cannot read arbitrary paths.
- `list_project_documents(project?)` shows indexed files and their metadata.
- The MCP server reads/writes `data/index.json`. Source documents go in the `knowledge_sources/Insight/` or `knowledge_sources/Review/` workspace folders; ask Copilot to index after adding/changing them.
- Each teammate runs `scripts/setup-copilot-mcp.ps1` after cloning; it writes the correct local paths to that user's Copilot MCP configuration and preserves other configured servers.
- For a verification prompt, ask Copilot: “Index the Insight docs with Team Knowledge Assistant, then find the installation steps. Do not answer without calling the tools.” Inspect the index/search calls and citation output.
