# Team Knowledge Assistant — MCP Setup and Usage

This guide explains the prerequisites, first-time setup, document locations, and Copilot Chat workflow for the local RAG assistant.

## What MCP and RAG do here

**MCP (Model Context Protocol)** connects GitHub Copilot Chat to local tools. This project uses MCP's **stdio transport**: Copilot starts a Python server process on the same computer and exchanges tool requests over standard input/output. It is not a web server, so you do not need a browser, Uvicorn, Docker, or a separately configured model API key.

**RAG (retrieval-augmented generation)** retrieves relevant passages from your indexed documents and gives those excerpts to Copilot as evidence. Copilot writes the final response and citations.

```mermaid
flowchart LR
    A[Approved PDF / DOCX / DOC files] --> B[Local document extraction]
    B --> C[Chunking and metadata]
    C --> D[Local JSON index]
    E[Copilot question] --> F[search_product_docs]
    D --> F
    F --> G[Relevant excerpts and citations]
    G --> H[GitHub Copilot writes grounded answer]
```

The local index uses BM25 text ranking. The index and source documents are local to each developer's checkout; this is **not a shared team service**.

## Prerequisites

Each developer needs:

1. Windows and PowerShell, with permission to run the setup script. If your organization manages PowerShell script execution, follow its policy; do not change it without approval.
2. Python 3.11 or newer. If the repository does not already have `.venv`, the setup script looks for the Windows `py` launcher first, then `python` on `PATH`.
3. VS Code with GitHub Copilot Chat enabled, and organization policy that permits Copilot MCP tools.
4. Internet access during initial setup so pip can install the Python packages.
5. Approved source files in PDF, DOCX, or legacy DOC format. Legacy `.doc` conversion requires LibreOffice (`soffice` or `libreoffice` on `PATH`). Scanned/image-only PDFs require OCR before indexing; OCR is not included.

No Uvicorn server, browser, Node.js, Docker, Ollama, OpenAI key, or separate embedding service is used by this Copilot-first workflow.

## First-time setup

1. Download or clone the repository and open its root folder in VS Code.
2. Open a PowerShell terminal in the repository root and run:

   `.\scripts\setup-copilot-mcp.ps1`

3. The script creates `.venv` if needed, installs the project, creates the Insight/Review source folders, and registers `teamKnowledgeAssistant` in the current user's Copilot MCP configuration. It preserves any other configured MCP servers.
4. Reload the VS Code window or start a fresh Copilot Chat session. If prompted, review and allow/trust the local `teamKnowledgeAssistant` MCP server.

The script is [scripts/setup-copilot-mcp.ps1](scripts/setup-copilot-mcp.ps1). It writes user-specific absolute paths to the current user's Copilot configuration; each teammate must run it on their own computer after getting the repository. The server config is not committed with the repository.

## Where to put documents

Add approved product documents under one of these folders:

- `knowledge_sources/Insight/`
- `knowledge_sources/Review/`

Recommended structure:

```text
knowledge_sources/
  Insight/
    Installation/Guides/installer-guide.pdf
    Manage Team Access/Test cases/access-qa.docx
  Review/
    Submit a Review/Test cases/review-submit.docx
```

The folder directly below the project is used as the feature tag; the next folder is used as document type. Files placed directly under `Insight/` or `Review/` are supported, but have less specific metadata. You can optionally supply a version when you ask Copilot to index.

Supported extensions are `.pdf`, `.docx`, and `.doc`. The indexer walks the selected project folder and its subfolders. It indexes all supported files it finds there, so keep unrelated/personal files (for example resumes, identity documents, payslips, or offer letters) out of these product-source folders.

## Index, then ask

After adding files or editing an existing file, ask Copilot Chat to refresh that project's index:

> Use Team Knowledge Assistant to index the Insight documents.

For Review, replace Insight with Review. The indexing tool reads that project's source folder, extracts text, splits it into overlapping chunks, and updates `data/index.json`. Re-index after changes; indexing is not automatic just because a file was copied into the folder.

Then ask a product or QA question, for example:

> Use the Insight documents to explain the installation workflow step by step. Include expected results where the source supports them and cite each source as [filename — page/section]. Do not add steps that are not in the documents.

Copilot should call `search_product_docs` before answering. Check the tool call and returned passages if the answer seems off. To see the indexed file list, ask:

> Use Team Knowledge Assistant to list the Insight documents.

### MCP tools

- `index_project_documents(project, version?)` — index/refresh supported files in the fixed Insight or Review folder. It only accepts those project names; it does not read arbitrary paths.
- `search_product_docs(query, project, version?, feature?, max_results?)` — return BM25-ranked excerpts with document metadata and citation labels.
- `list_project_documents(project?)` — list indexed source filenames and tags.

### Citation behavior

PDF source locations are labeled by page. DOCX headings are retained as section labels where available. DOC files are converted to text through LibreOffice and are labeled as document content. When evidence is missing, Copilot should say so rather than inventing product behavior or test steps.

## Troubleshooting

- **The MCP server/tools do not appear:** rerun the setup script, ensure it completed successfully, reload VS Code or open a fresh Copilot Chat session, and approve the server trust prompt if shown.
- **The setup script cannot create `.venv`:** install Python 3.11+ and make sure `py` or `python` is available in PowerShell. If `.venv` exists but uses an older Python, recreate it with a supported interpreter before rerunning setup.
- **No documents indexed:** verify that files are under `knowledge_sources/Insight/` or `knowledge_sources/Review/`, use PDF/DOCX/DOC, then explicitly ask Copilot to run `index_project_documents` for that project.
- **A file fails to parse:** check the indexing result's error for that filename. Convert unsupported/corrupt DOC files to DOCX; install LibreOffice for legacy DOC conversion; OCR image-only PDFs first.
- **No useful passages returned:** check project/version/feature filters, try exact feature terms from the folder/file, and verify that the relevant file appears in `list_project_documents`.
- **The repository moved:** rerun the setup script so the user's Copilot configuration receives the new absolute paths.

## Data handling and limitations

Retrieved excerpts are included in the Copilot Chat conversation so Copilot can answer. Use internal documents only if your organization approves their use with your Copilot plan and configuration. Do not index personal identity, financial, or employment documents in the product knowledge folders. Never commit secrets, local index files, or business documents.

The current JSON index is per checkout and is intended for local evaluation, not concurrent use by a 30-person team. A shared deployment would need approved shared storage, SSO, project-level authorization, audit logs, encryption, backup/retention policies, monitoring, and a reviewed data-handling design before network exposure.
