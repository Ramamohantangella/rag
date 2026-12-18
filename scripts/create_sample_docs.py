"""Generate synthetic DOCX documents for trying the local RAG demo."""

from pathlib import Path

from docx import Document


OUTPUT_DIR = Path(__file__).resolve().parents[1] / "sample_docs"
SAMPLE_NOTICE = "Synthetic sample for testing only — not real Insight or Review product guidance."


def add_document(filename: str, title: str, sections: list[tuple[str, list[str]]]) -> None:
    document = Document()
    document.add_heading(title, 0)
    document.add_paragraph(SAMPLE_NOTICE, style="Subtitle")
    for heading, paragraphs in sections:
        document.add_heading(heading, level=1)
        for paragraph in paragraphs:
            document.add_paragraph(paragraph)
    document.save(OUTPUT_DIR / filename)


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    add_document(
        "Insight_Installation_Guide.docx",
        "Insight Demo — Installation Guide",
        [
            ("Purpose", ["This fictional guide describes a demo installation workflow for a made-up desktop client."]),
            ("Before you begin", ["Use a test workstation with at least 8 GB of available memory.", "The installer file is named InsightDemo-1.0.0.msi in this fictional scenario."]),
            ("Installation steps", ["1. Close any running copy of the demo client.", "2. Double-click InsightDemo-1.0.0.msi.", "3. Accept the demo license screen and choose the default installation folder.", "4. Select Install and wait for the progress indicator to finish.", "5. Select Finish, then launch Insight Demo from the desktop shortcut."]),
            ("Expected result", ["The demo sign-in window opens and displays version 1.0.0."]),
            ("Troubleshooting", ["If the installer reports that the application is open, close the demo client and retry.", "If installation still fails, record the displayed error text and give it to the test coordinator."]),
        ],
    )
    add_document(
        "Insight_Access_Workflow_Test_Cases.docx",
        "Insight Demo — Manage Team Access",
        [
            ("Feature overview", ["This fictional feature lets a workspace owner invite a teammate and assign either Viewer or Editor access."]),
            ("Invite workflow", ["1. Open Settings from the main navigation.", "2. Select Team Access, then choose Invite teammate.", "3. Enter a test email address and select Viewer or Editor.", "4. Select Send invitation.", "5. Confirm the new teammate appears in the pending invitations list with the selected role."]),
            ("Acceptance test cases", ["AT-01 — Valid invite: provide a valid test email and Viewer role; expect a pending invitation with Viewer access.", "AT-02 — Required email: leave the email field blank; expect inline validation and no invitation.", "AT-03 — Role selection: invite one test account as Editor; expect Editor in the pending list.", "AT-04 — Cancel: close the invitation dialog before sending; expect no new pending invitation."]),
            ("Test preconditions", ["Sign in to the fictional demo workspace as its owner.", "Use test accounts only; this sample does not describe any real identity system."]),
        ],
    )
    add_document(
        "Review_Submission_Workflow_Test_Cases.docx",
        "Review Demo — Submit a Review",
        [
            ("Feature overview", ["This fictional workflow submits a draft item for review and tracks its review status."]),
            ("Submit workflow", ["1. Open a draft item from the Review Demo work queue.", "2. Check that the title and description are populated.", "3. Select Submit for review.", "4. In the confirmation dialog, select Confirm.", "5. Verify the item status changes to In review and the activity panel records the submission."]),
            ("QA test cases", ["TC-01 — Successful submission: submit a complete draft; expect In review status and an activity entry.", "TC-02 — Missing title: clear the title and submit; expect a required-field message and the status remains Draft.", "TC-03 — Cancel confirmation: select Submit for review, then Cancel; expect the item to remain Draft.", "TC-04 — Duplicate submission: submit an item already In review; expect the action to be unavailable or a clear validation message."]),
            ("Test preconditions", ["Use a fictional test workspace and a draft item created for QA.", "These cases are illustrative only and should not be treated as requirements for a real product."]),
        ],
    )
    print(f"Created 3 synthetic DOCX files in: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
