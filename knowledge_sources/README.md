# Source document drop zone

Put product source files under the matching project folder. Supported extensions: `.pdf`, `.docx`, and `.doc` (legacy DOC requires LibreOffice).

Recommended folder layout:

```text
knowledge_sources/
  Insight/
    Installation/Guides/installer-guide.pdf
    Manage Team Access/Test cases/access-qa.docx
  Review/
    Submit a Review/Test cases/review-submit.docx
```

The folder directly below the project is used as the feature tag; the next folder is used as document type. You can also put documents directly under `Insight/` or `Review/`, but feature and type metadata will be less specific.

These are local source inputs and are excluded from Git to help prevent internal docs from being committed. After adding or changing files, ask Copilot Chat to run `index_project_documents` for that project. Then ask questions and Copilot will search the local index with `search_product_docs`.

Do not add confidential documents unless your organization approves sending retrieved excerpts to GitHub Copilot Chat. This local prototype is not a shared team index; each developer's computer has its own files and index.
