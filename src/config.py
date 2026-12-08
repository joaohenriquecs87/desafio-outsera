import os
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
CSV_PATH = Path(os.getenv("CSV_PATH", BASE_DIR / "Movielist.csv"))
