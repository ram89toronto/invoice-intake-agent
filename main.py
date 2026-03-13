import asyncio
import json

from dotenv import load_dotenv
from agents import Runner

from app.agents import planner_agent, communications_agent
from app.config import EMAIL_PATH, PDF_PATH
from app.tools.email_tools import build_email_workflow_context
from app.tools.header_image_tools import extract_header_fields_from_invoice_image
from app.tools.invoice_output_builder import build_invoice_data
from app.tools.output_tools import write_json_output, write_text_output
from app.tools.pdf_tools import (
    extract_pdf_text,
    extract_tax_summary_text,
    extract_delivery_allocation_text,
)
from app.tools.table_tools import extract_line_item_tables


async def main() -> None:
    load_dotenv()
    print("Starting main...")

    email_context = build_email_workflow_context(EMAIL_PATH)

    full_pdf_text = extract_pdf_text(PDF_PATH)
    tax_summary_text = extract_tax_summary_text(PDF_PATH)
    delivery_allocation_text = extract_delivery_allocation_text(PDF_PATH)
    line_item_tables = extract_line_item_tables(PDF_PATH)
    header_image_fields = extract_header_fields_from_invoice_image(PDF_PATH)

    print("Header image fields:", header_image_fields)
    print("Email subject:", email_context.subject)
    print("Expected PO:", email_context.po_number_expected)
    print("Line item tables found:", len(line_item_tables))
    print("Tax summary preview:", tax_summary_text[:300])
    print("Delivery allocation preview:", delivery_allocation_text[:300])

    planner_input = {
        "email_context": email_context.model_dump(),
        "invoice_context": {
            "full_pdf_text_preview": full_pdf_text[:2000],
            "tax_summary_text": tax_summary_text,
            "delivery_allocation_text": delivery_allocation_text,
            "line_item_table_count": len(line_item_tables),
            "line_item_table_previews": [
                table.head(10).fillna("").to_dict(orient="records")
                for table in line_item_tables
            ],
            "header_image_fields": header_image_fields,
        },
    }

    print("Built planner input")
    print("Calling planner agent...")

    planner_input_text = json.dumps(planner_input, ensure_ascii=False, indent=2)

    planner_result = await Runner.run(
        planner_agent,
        planner_input_text,
    )

    print("Planner call finished")
    print("\nPlanner result:")
    print(planner_result.final_output)

    invoice_data = build_invoice_data(
        header_image_fields=header_image_fields,
        full_pdf_text=full_pdf_text,
        tax_summary_text=tax_summary_text,
        delivery_allocation_text=delivery_allocation_text,
        line_item_tables=line_item_tables,
        planner_action=planner_result.final_output.action,
        planner_issues=planner_result.final_output.issues,
    )

    communications_input = {
        "planner_decision": planner_result.final_output.model_dump(),
        "email_context": email_context.model_dump(),
        "invoice_context": invoice_data,
    }

    communications_input_text = json.dumps(
        communications_input,
        ensure_ascii=False,
        indent=2,
    )

    print("\nCalling communications agent...")

    communications_result = await Runner.run(
        communications_agent,
        communications_input_text,
    )

    print("Communications call finished")
    print("\nCommunications result:")
    print(communications_result.final_output)

    planner_output = planner_result.final_output.model_dump()
    communications_output = communications_result.final_output.model_dump()

    write_json_output(planner_output, "planner_result.json")
    write_json_output(communications_output, "final_output.json")
    write_text_output(
        communications_result.final_output.message_body,
        "final_message.txt",
    )

    print("\nSaved outputs to output/")


if __name__ == "__main__":
    asyncio.run(main())