from .base import BiomarkerExtractor
import re
import json
from typing import List, Dict, Any

class RegexBiomarkerExtractor(BiomarkerExtractor):
    def __init__(self):
        with open("canonical_marker_dict.json", "r") as f:
            self.markers: Dict[str, Dict[str, Any]] = json.load(f)

    def extract(self, text: str) -> List[Dict[str, str]]:
        results: List[Dict[str, str]] = []
        for marker, data in self.markers.items():
            pattern: str = data.get("pattern", "")
            units: str = data.get("units", "unknown")
            match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
            if match:
                value = match.group(1)
                results.append({
                    "marker": marker,
                    "value": value,
                    "units": units,
                    "source": "regex",
                    "doctor": "",
                    "date": "unknown"
                })
        return results
