from pathlib import Path
import os

# Project paths
ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"

# Ensure data directories exist
RAW_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# Time scope for the project (ISO-8601 UTC)
START_DATE = "2022-01-01T00:00:00Z"
CUTOFF_DATE = "2026-10-31T23:59:59Z"

# Quality filter thresholds for final clean dataset
MIN_LIKES = 10
MIN_DOWNLOADS_ALL_TIME = 10

# Hugging Face Hub API settings
HF_MODELS_API_URL = "https://huggingface.co/api/models"
HF_TOKEN = os.getenv("HF_TOKEN", "").strip()
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "").strip()

# Request settings
DEFAULT_TIMEOUT = 30
MAX_RETRIES = 5
BASE_BACKOFF_SECONDS = 2.0
REQUEST_DELAY_SECONDS = 0.5
