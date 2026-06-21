from pathlib import Path
from datetime import datetime
from typing import Optional, List, Dict, Any
from extractors.regex_extractor import RegexBiomarkerExtractor
import json
from threading import Lock

class RecordStore:
    def __init__(self, index_path: Optional[Path] = None):
        self.index_path = index_path or Path(__file__).parent.parent / "file_index.json"
        self.lock = Lock()
        self.extractor = RegexBiomarkerExtractor()

    def _load_index(self) -> Dict[str, Dict[str, Any]]:
        if not self.index_path.exists():
            print(f"📂 Loading from {self.index_path}")
            print("🚫 File not found!")
            return {}

        with self.lock:
            with open(self.index_path, "r", encoding="utf-8") as f:
                return json.load(f)

    def load_records_in_range(self, start_date: Optional[str], end_date: Optional[str]) -> List[Dict[str, Any]]:
        index: Dict[str, Dict[str, Any]] = self._load_index()
        records: List[Dict[str, Any]] = []

        for meta in index.values():
            ocr_text = meta.get("ocr_text", "")
            if not ocr_text:
                continue

            extracted = self.extractor.extract(ocr_text)
            for item in extracted:
                item["filename"] = meta.get("filename", "")
                item["date"] = meta.get("created", "")[:10]
                records.append(item)

        # Apply optional date filtering
        if start_date or end_date:
            def in_range(date_str: str) -> bool:
                try:
                    d = datetime.strptime(date_str, "%Y-%m-%d")
                    if start_date and d < datetime.strptime(start_date, "%Y-%m-%d"):
                        return False
                    if end_date and d > datetime.strptime(end_date, "%Y-%m-%d"):
                        return False
                    return True
                except Exception:
                    return False

            records = [r for r in records if "date" in r and in_range(r["date"])]

        return records
