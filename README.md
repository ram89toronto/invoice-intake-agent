# Invoice Intake Agent

An OpenAI Agents SDK + Python toolchain project that processes an invoice intake workflow from:

- an incoming email
- an attached invoice PDF

It extracts:
- invoice header fields from embedded image/header content
- tax summary
- delivery/site allocations
- partial line items
- workflow routing context from the email

Then it:
- decides the next operational action with a planner agent
- generates the final operational message with a communications agent
- writes structured JSON and text outputs to `output/`

## What this project does

This project simulates an Accounts Payable invoice intake workflow for a multi-site furniture delivery invoice.

### Inputs
- `data/email.txt`
- `data/Invoice.pdf`

### Outputs
- `output/planner_result.json`
- `output/final_output.json`
- `output/final_message.txt`

## Tech stack

- Python 3.12
- `uv`
- OpenAI Agents SDK
- `tabula-py`
- PyMuPDF (`fitz`)
- `pregex`
- `python-dotenv`

## Project structure

```text
invoice-intake-agent/
├── app/
│   ├── agents.py
│   ├── config.py
│   ├── prompts.py
│   ├── schemas.py
│   └── tools/
│       ├── email_tools.py
│       ├── header_image_tools.py
│       ├── invoice_output_builder.py
│       ├── output_tools.py
│       ├── pdf_tools.py
│       └── table_tools.py
├── data/
│   ├── email.txt
│   └── Invoice.pdf
├── output/
├── main.py
├── pyproject.toml
├── .env.example
├── .gitignore
└── run.sh
```