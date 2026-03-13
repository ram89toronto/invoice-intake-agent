import os
from dotenv import load_dotenv

load_dotenv()

EMAIL_PATH = "data/Email.json"
PDF_PATH = "data/Invoice.pdf"

MODEL_PLANNER = os.getenv("MODEL_PLANNER", "gpt-5-mini")
MODEL_COMMS = os.getenv("MODEL_COMMS", "gpt-5-nano")
TEMPERATURE = float(os.getenv("TEMPERATURE", "0"))