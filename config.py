import os
from dotenv import load_dotenv

load_dotenv()  # loads .env file automatically

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
TEMPERATURE = float(os.getenv("TEMPERATURE", 0.7))

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY is missing in .env file")
