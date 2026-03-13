from typing import Any

from pregex.core.pre import Pregex
from pregex.core.groups import Capture


def _captures(pattern: Pregex, text: str) -> tuple[str, ...] | None:
    captures = pattern.get_captures(text)
    if not captures:
        return None
    return tuple(captures[0])


def _to_float(value: str | None) -> float | None:
    if value is None:
        return None
    cleaned = value.replace(",", "").strip()
    if not cleaned:
        return None
    try:
        return float(cleaned)
    except ValueError:
        return None


def parse_subtotal_and_total_tax(
    full_pdf_text: str,
) -> tuple[float | None, float | None]:
    subtotal = None
    total_tax = None

    subtotal_pattern = Pregex("Subtotal (before tax): ") + Capture(
        Pregex(r"[0-9,]+\.[0-9]{2}", escape=False)
    )
    total_tax_pattern = Pregex("Total Tax: ") + Capture(
        Pregex(r"[0-9,]+\.[0-9]{2}", escape=False)
    )

    for raw_line in full_pdf_text.splitlines():
        line = raw_line.strip()
        if not line:
            continue

        subtotal_caps = _captures(subtotal_pattern, line)
        if subtotal_caps:
            subtotal = _to_float(subtotal_caps[0])

        total_tax_caps = _captures(total_tax_pattern, line)
        if total_tax_caps:
            total_tax = _to_float(total_tax_caps[0])

    return subtotal, total_tax


def parse_tax_summary(tax_summary_text: str) -> list[dict[str, Any]]:
    lines = [line.strip() for line in tax_summary_text.splitlines() if line.strip()]
    tax_rows: list[dict[str, Any]] = []

    i = 0
    while i < len(lines):
        line = lines[i]

        if line == "Ontario (Sites A + B)" and i + 3 < len(lines):
            tax_rows.append(
                {
                    "jurisdiction": "Ontario",
                    "taxable_amount": _to_float(lines[i + 1]),
                    "tax_type": lines[i + 2],
                    "tax_amount": _to_float(lines[i + 3]),
                }
            )
            i += 4
            continue

        if line == "Québec (Site C)" and i + 3 < len(lines):
            tax_rows.append(
                {
                    "jurisdiction": "Québec",
                    "taxable_amount": _to_float(lines[i + 1]),
                    "tax_type": lines[i + 2],
                    "tax_amount": _to_float(lines[i + 3]),
                }
            )
            i += 4
            continue

        i += 1

    return tax_rows


def parse_delivery_allocations(delivery_text: str) -> list[dict[str, Any]]:
    lines = [line.strip() for line in delivery_text.splitlines() if line.strip()]
    sites: list[dict[str, Any]] = []
    current: dict[str, Any] | None = None

    site_header = (
        Capture(Pregex(r"Site [A-Z]", escape=False))
        + " — "
        + Capture(Pregex(r".+?(?= \()", escape=False))
        + " ("
        + Capture(Pregex(r"[^)]+", escape=False))
        + ")"
    )
    delivery_service = Pregex("Delivery Service: ") + Capture(
        Pregex(r".+", escape=False)
    )
    preferred_window = Pregex("Preferred Delivery Window: ") + Capture(
        Pregex(r".+", escape=False)
    )

    def flush() -> None:
        nonlocal current
        if current:
            sites.append(current)
            current = None

    for line in lines:
        site_caps = _captures(site_header, line)
        if site_caps:
            flush()
            site_name, location_name, cost_centre = site_caps
            province = (
                "QC"
                if ("Montréal" in location_name or "Québec" in location_name)
                else "ON"
            )
            current = {
                "site_name": site_name,
                "province": province,
                "cost_centre": cost_centre,
                "delivery_window": None,
                "notes": "",
            }
            continue

        if current is None:
            continue

        service_caps = _captures(delivery_service, line)
        if service_caps:
            current["notes"] = service_caps[0].replace("ò", ":").strip()
            continue

        window_caps = _captures(preferred_window, line)
        if window_caps:
            current["delivery_window"] = (
                window_caps[0].replace("ò", ":").replace(", ", " ").strip()
            )
            continue

    flush()
    return sites


def normalize_line_items_from_tables(line_item_tables: list) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    current: dict[str, Any] | None = None

    line_no_pattern = Pregex(r"^\d+(?:\.0)?$", escape=False)
    sku_fragment_pattern = Pregex(r"^[A-Z0-9-]+$", escape=False)
    money_pattern = Pregex(r"^[0-9,]+\.[0-9]{2}$", escape=False)
    qty_pattern = Pregex(r"^[0-9]+(?:\.[0-9]+)?$", escape=False)

    def is_line_no(v: str) -> bool:
        return bool(line_no_pattern.get_matches(v))

    def is_money(v: str) -> bool:
        return bool(money_pattern.get_matches(v))

    def is_qty(v: str) -> bool:
        return bool(qty_pattern.get_matches(v))

    def is_sku_fragment(v: str) -> bool:
        return bool(sku_fragment_pattern.get_matches(v)) and "-" in v and len(v) <= 24

    def flush() -> None:
        nonlocal current
        if not current:
            return

        sku = "".join(current["sku_parts"]).replace("--", "-").strip("-") or None
        description = " ".join(
            part for part in current["description_parts"] if part
        ).strip()
        description = " ".join(description.split()) if description else None

        items.append(
            {
                "line_no": current["line_no"],
                "sku": sku,
                "description": description,
                "quantity": current["quantity"],
                "unit_price": current["unit_price"],
                "line_total": current["line_total"],
            }
        )
        current = None

    for table in line_item_tables:
        clean = table.fillna("")
        for row in clean.to_dict(orient="records"):
            values = [str(v).strip() for v in row.values() if str(v).strip()]
            if not values:
                continue

            numeric_line = next((v for v in values if is_line_no(v)), None)

            if numeric_line:
                line_no = int(float(numeric_line))
                if current and current["line_no"] != line_no:
                    flush()

                if current is None:
                    current = {
                        "line_no": line_no,
                        "sku_parts": [],
                        "description_parts": [],
                        "quantity": None,
                        "unit_price": None,
                        "line_total": None,
                    }

                money_values = [v for v in values if is_money(v)]
                qty_values = [v for v in values if is_qty(v) and not is_line_no(v)]

                if len(money_values) >= 2:
                    current["unit_price"] = _to_float(money_values[-2])
                    current["line_total"] = _to_float(money_values[-1])

                if qty_values:
                    current["quantity"] = _to_float(qty_values[0])

                for v in values:
                    if is_line_no(v) or is_money(v) or is_qty(v):
                        continue
                    if is_sku_fragment(v):
                        current["sku_parts"].append(v)
                    else:
                        current["description_parts"].append(v)
                continue

            if current:
                for v in values:
                    if is_money(v) or is_qty(v):
                        continue
                    if is_sku_fragment(v):
                        current["sku_parts"].append(v)
                    else:
                        current["description_parts"].append(v)

    flush()

    cleaned = [
        item
        for item in items
        if item["line_no"] is not None and item["line_total"] is not None
    ]

    return cleaned


def build_invoice_data(
    header_image_fields: dict[str, Any],
    full_pdf_text: str,
    tax_summary_text: str,
    delivery_allocation_text: str,
    line_item_tables: list,
    planner_action: str,
    planner_issues: list[str],
) -> dict[str, Any]:
    subtotal, total_tax = parse_subtotal_and_total_tax(full_pdf_text)
    tax_rows = parse_tax_summary(tax_summary_text)
    site_allocations = parse_delivery_allocations(delivery_allocation_text)
    line_items = normalize_line_items_from_tables(line_item_tables)

    provinces = sorted({site["province"] for site in site_allocations})
    cost_centres = [site["cost_centre"] for site in site_allocations]

    return {
        "vendor_name": header_image_fields.get("vendor_name"),
        "invoice_number": header_image_fields.get("invoice_number"),
        "invoice_date": header_image_fields.get("invoice_date"),
        "due_date": header_image_fields.get("due_date"),
        "payment_terms": "Net 30",
        "po_number": header_image_fields.get("customer_po_number"),
        "project_name": "Harborview Seating Refresh — Phase 2",
        "currency": header_image_fields.get("currency"),
        "subtotal": subtotal,
        "total_tax": total_tax,
        "total_due": header_image_fields.get("total_due"),
        "cost_centres": cost_centres,
        "provinces": provinces,
        "line_items": line_items,
        "tax_summary": tax_rows,
        "site_allocations": site_allocations,
        "notes": planner_issues,
        "next_action": planner_action,
    }
