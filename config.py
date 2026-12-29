import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

GOOGLE_CREDENTIALS_PATH = BASE_DIR / os.getenv(
    "GOOGLE_CREDENTIALS_PATH", "credentials.json"
)

GOOGLE_TOKEN_PATH = BASE_DIR / os.getenv(
    "GOOGLE_TOKEN_PATH", "token.json"
)

GOOGLE_DRIVE_FOLDER_ID = os.getenv("GOOGLE_DRIVE_FOLDER_ID")

GOOGLE_SCOPES = [
    "https://www.googleapis.com/auth/drive.readonly"
]

EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL", "all-MiniLM-L6-v2"
)

CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "200"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "40"))
TOP_K = int(os.getenv("TOP_K", "5"))

DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL", "gemini-3.5-flash-lite"
)

MIN_SIMILARITY = float(
    os.getenv("MIN_SIMILARITY", "0.30")
)