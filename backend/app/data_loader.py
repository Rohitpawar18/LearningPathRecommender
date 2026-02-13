import json
from pathlib import Path
from typing import List

from .models import Course

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def load_catalog() -> List[Course]:
    catalog_path = DATA_DIR / "catalog.json"
    with catalog_path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    return [Course(**item) for item in data]


def load_progress() -> dict:
    progress_path = DATA_DIR / "progress.json"
    with progress_path.open("r", encoding="utf-8") as handle:
        return json.load(handle)
