from typing import List, Dict

class BiomarkerExtractor:
    def extract(self, text: str) -> List[Dict[str, str]]:
        raise NotImplementedError("Override in subclass")
