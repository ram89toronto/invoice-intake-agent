import fitz


def extract_pdf_text(pdf_path: str) -> str:
    doc = fitz.open(pdf_path)
    parts = []

    for page_number, page in enumerate(doc, start=1):
        text = page.get_text("text")
        if text:
            parts.append(f"--- PAGE {page_number} ---\n{text}")

    doc.close()
    return "\n\n".join(parts)


def extract_page_text(pdf_path: str, page_number: int) -> str:
    doc = fitz.open(pdf_path)

    if page_number < 1 or page_number > len(doc):
        doc.close()
        raise ValueError(f"Invalid page number: {page_number}")

    page = doc[page_number - 1]
    text = page.get_text("text")
    doc.close()

    return text or ""


def extract_section_from_text(full_text: str, start_marker: str, end_marker: str | None = None) -> str:
    text_lower = full_text.lower()
    start_index = text_lower.find(start_marker.lower())

    if start_index == -1:
        return ""

    section = full_text[start_index:]

    if end_marker:
        end_index = section.lower().find(end_marker.lower())
        if end_index != -1:
            section = section[:end_index]

    return section.strip()


def extract_tax_summary_text(pdf_path: str) -> str:
    page_4_text = extract_page_text(pdf_path, 4)

    return extract_section_from_text(
        full_text=page_4_text,
        start_marker="Tax Summary (Based on Ship-To Jurisdiction)",
        end_marker="Delivery Allocation by Site (Operational Breakdown)",
    )


def extract_delivery_allocation_text(pdf_path: str) -> str:
    page_4_text = extract_page_text(pdf_path, 4)
    page_5_text = extract_page_text(pdf_path, 5)

    combined_text = page_4_text + "\n\n" + page_5_text

    section = extract_section_from_text(
        full_text=combined_text,
        start_marker="Delivery Allocation by Site (Operational Breakdown)",
        end_marker="Packing List Summary (For Receiving + Inventory Control)",
    )

    cleaned_lines = []
    for line in section.splitlines():
        stripped = line.strip()

        if not stripped:
            continue

        if stripped == "Assignment.md":
            continue

        if stripped.endswith("/ 8"):
            continue

        if stripped == "2026-01-26":
            continue

        cleaned_lines.append(stripped)

    return "\n".join(cleaned_lines)