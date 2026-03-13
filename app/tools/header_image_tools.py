import base64
import json
from pathlib import Path

import fitz
from openai import OpenAI


def render_pdf_page_to_png_base64(pdf_path: str, page_number: int = 1, zoom: float = 2.0) -> str:
    doc = fitz.open(pdf_path)
    page = doc[page_number - 1]
    matrix = fitz.Matrix(zoom, zoom)
    pix = page.get_pixmap(matrix=matrix, alpha=False)
    png_bytes = pix.tobytes("png")
    doc.close()
    return base64.b64encode(png_bytes).decode("utf-8")


def extract_header_fields_from_invoice_image(pdf_path: str, model: str = "gpt-5-mini") -> dict:
    """
    Render page 1 of the PDF to an image and ask the model to extract only the
    invoice header fields that may be present in the image/header block.
    """
    client = OpenAI()

    image_b64 = render_pdf_page_to_png_base64(pdf_path, page_number=1, zoom=2.0)

    prompt = """
Extract the invoice header fields visible in this invoice image.

Return JSON only with these keys:
{
  "vendor_name": string | null,
  "invoice_number": string | null,
  "invoice_date": string | null,
  "due_date": string | null,
  "total_due": number | null,
  "currency": string | null,
  "customer_po_number": string | null,
  "customer_account": string | null
}

Rules:
- Do not invent values.
- If a field is not clearly visible, return null.
- For total_due, return a number only.
- Currency should be "CAD" if the image shows Total Due (CAD).
- Focus on the invoice summary/header block only.
"""

    response = client.responses.create(
        model=model,
        input=[{
            "role": "user",
            "content": [
                {"type": "input_text", "text": prompt},
                {
                    "type": "input_image",
                    "image_url": f"data:image/png;base64,{image_b64}",
                    "detail": "high",
                },
            ],
        }],
    )

    text = response.output_text.strip()
    return json.loads(text)
