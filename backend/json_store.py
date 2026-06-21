import json
from pathlib import Path
from threading import Lock
from typing import Dict, Any

INDEX_PATH = Path(__file__).parent / "file_index.json"
_lock = Lock()

# Ensure index file exists
if not INDEX_PATH.exists():
    with open(INDEX_PATH, "w") as f:
        json.dump({}, f)

def load_index() -> Dict[str, Dict[str, Any]]:
    print("indexpath=", INDEX_PATH)
    with _lock:
        with open(INDEX_PATH, "r", encoding="utf-8") as f:
            return json.load(f)

def save_index(index: Dict[str, Dict[str, Any]]):
    with _lock:
        with open(INDEX_PATH, "w", encoding="utf-8") as f:
            json.dump(index, f, indent=2)

def add_file_metadata(metadata: Dict[str, Any]):
    index = load_index()
    key: str = metadata["filename"]

    if key in index:
        return  # Already tracked

    # If metadata includes parsed records, store them
    index[key] = metadata
    save_index(index)
