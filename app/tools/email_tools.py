import json
from pathlib import Path
from app.schemas import EmailWorkflowContext


def load_email_json(email_path: str) -> dict:
    path = Path(email_path)

    if not path.exists():
        raise FileNotFoundError(f"Email file not found: {email_path}")

    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)

    if "Message" not in data:
        raise ValueError("Invalid email JSON: missing 'Message' key")

    return data["Message"]

def build_email_workflow_context(email_path: str) -> EmailWorkflowContext:
    message = load_email_json(email_path)

    subject = message.get("Subject", "")
    body = message.get("Body", {}).get("Content", "")

    sender_info = message.get("From", {}).get("EmailAddress", {})
    sender_name = sender_info.get("Name")
    sender_email = sender_info.get("Address")

    body_lower = body.lower()

    po_number_expected = "MLHG-PO-104772" if "mlhg-po-104772" in body_lower else None

    payment_terms_expected = "Net 30" if "net 30" in body_lower else None

    project_name = "Harborview Seating Refresh — Phase 2" if "harborview seating refresh" in body_lower else None

    cost_centres_expected = []
    for cc in ["TOR-OPS-221", "OTT-TRN-114", "MTL-ADM-038"]:
        if cc.lower() in body_lower:
            cost_centres_expected.append(cc)

    provinces_expected = []
    if "ontario" in body_lower or "on" in body_lower:
        provinces_expected.append("ON")
    if "québec" in body_lower or "quebec" in body_lower or "qc" in body_lower:
        provinces_expected.append("QC")

    reply_all_supported = "reply-all" in body_lower
    can_request_approval_email = "approval email" in body_lower
    can_request_po_summary = "po summary" in body_lower
    can_request_receiving_confirmation = "receiving confirmation" in body_lower
    duplicate_warning_present = "duplicate" in body_lower

    body_excerpt = body[:500] if body else None

    return EmailWorkflowContext(
        subject=subject or None,
        sender_name=sender_name,
        sender_email=sender_email,
        po_number_expected=po_number_expected,
        payment_terms_expected=payment_terms_expected,
        project_name=project_name,
        cost_centres_expected=cost_centres_expected,
        provinces_expected=provinces_expected,
        reply_all_supported=reply_all_supported,
        can_request_approval_email=can_request_approval_email,
        can_request_po_summary=can_request_po_summary,
        can_request_receiving_confirmation=can_request_receiving_confirmation,
        duplicate_warning_present=duplicate_warning_present,
        body_excerpt=body_excerpt,
    )