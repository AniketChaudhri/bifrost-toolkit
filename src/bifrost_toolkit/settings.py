import os

from dotenv import load_dotenv

load_dotenv()

BIFROST_BASE_URL = os.getenv("BIFROST_BASE_URL", "http://localhost:8080")
BIFROST_VIRTUAL_KEY = os.getenv("BIFROST_VIRTUAL_KEY", "")

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY", "")

GROQ_MODEL = "openai/gpt-oss-120b"
MISTRAL_MODEL = "mistral-large-latest"

DEFAULT_MODEL = f"groq/{GROQ_MODEL}"
DEFAULT_FALLBACK = f"mistral/{MISTRAL_MODEL}"
