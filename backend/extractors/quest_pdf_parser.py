"""
Quest Diagnostics PDF Parser

Extracts lab results from Quest PDF reports into structured JSON.
Handles multiple test types (metabolic panel, lipid panel, CBC, etc.)
"""

import re
from typing import List, Dict, Any, Optional
from datetime import datetime
import fitz  # PyMuPDF


class QuestPDFParser:
    """Parse Quest Diagnostics PDF results."""
    
    def __init__(self):
        # Common Quest test types / panels
        self.test_type_patterns = {
            "metabolic_panel": r"(glucose|calcium|phosphorus|magnesium|sodium|potassium|chloride|bicarbonate|bun|creatinine|albumin|total protein|ast|alt|alkaline phosphatase|bilirubin)",
            "lipid_panel": r"(total cholesterol|ldl|hdl|triglycerides|cholesterol)",
            "cbc": r"(wbc|rbc|hemoglobin|hematocrit|mcv|mch|mchc|platelet)",
            "thyroid": r"(tsh|free t3|free t4|t3|t4)",
            "liver_function": r"(ast|alt|alkaline phosphatase|bilirubin|albumin|total protein)",
            "renal": r"(creatinine|bun|egfr|cystatin)",
            "other": r".*"
        }
    
    def parse_pdf(self, pdf_path: str) -> Dict[str, Any]:
        """
        Extract lab results from a Quest PDF.
        
        Returns:
            {
                "filename": str,
                "file_type": "quest_pdf",
                "test_date": "YYYY-MM-DD",
                "results": [
                    {
                        "test_name": str,
                        "value": str,
                        "units": str,
                        "reference_range": str,
                        "flag": str (empty, "H", "L", "C"),
                        "test_type": str (metabolic_panel, lipid_panel, etc.),
                        "notes": str
                    },
                    ...
                ],
                "parsed_at": "ISO timestamp",
                "raw_text": str (for debugging)
            }
        """
        try:
            # Extract text from PDF
            doc = fitz.open(pdf_path)
            text = ""
            for page in doc:
                text += page.get_text()
            doc.close()
            
            # Parse extracted text
            results = self._parse_text(text)
            
            # Add metadata
            results["filename"] = pdf_path.split("/")[-1]
            results["file_type"] = "quest_pdf"
            results["parsed_at"] = datetime.now().isoformat()
            results["raw_text"] = text[:2000]  # Store first 2000 chars for debugging
            
            return results
        except Exception as e:
            return {
                "filename": pdf_path.split("/")[-1],
                "file_type": "quest_pdf",
                "error": str(e),
                "results": []
            }
    
    def _parse_text(self, text: str) -> Dict[str, Any]:
        """Parse extracted PDF text into structured results."""
        results = {
            "test_date": self._extract_test_date(text),
            "results": [],
        }
        
        # Split text into lines
        lines = text.split("\n")
        
        # Parse each line for test results
        for i, line in enumerate(lines):
            test_result = self._parse_line(line)
            if test_result:
                results["results"].append(test_result)
        
        return results
    
    def _extract_test_date(self, text: str) -> Optional[str]:
        """Extract test collection date from PDF text."""
        # Look for "Test Date", "Collected", "Collection Date" patterns
        patterns = [
            r"(?:Test Date|Collection Date|Collected)[\s:]*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})",
            r"(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})",
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                date_str = match.group(1)
                # Normalize to YYYY-MM-DD
                return self._normalize_date(date_str)
        
        return None
    
    def _normalize_date(self, date_str: str) -> str:
        """Convert date string to YYYY-MM-DD format."""
        # Try common Quest date formats
        formats = [
            "%m/%d/%Y",
            "%m-%d-%Y",
            "%m/%d/%y",
            "%m-%d-%y",
            "%d/%m/%Y",
            "%d-%m-%Y",
        ]
        
        for fmt in formats:
            try:
                dt = datetime.strptime(date_str, fmt)
                return dt.strftime("%Y-%m-%d")
            except ValueError:
                continue
        
        return date_str
    
    def _parse_line(self, line: str) -> Optional[Dict[str, str]]:
        """Parse a single line for a test result."""
        # Skip empty lines and headers
        line = line.strip()
        if not line or len(line) < 5:
            return None
        
        # Quest format typically:
        # TEST NAME        VALUE    UNITS    REF RANGE        FLAG
        # or
        # TEST NAME        VALUE    UNITS    REF RANGE        L/H/C
        
        # Use regex to match pattern: text | number | text | range | optional flag
        # This is a heuristic; real Quest PDFs may vary
        pattern = r"^([A-Za-z\s\(\)\/\-]+?)\s+([0-9.,\<\>]+)\s+([A-Za-z%\/\-]+?)\s+([\d\.]+\s*[-–]\s*[\d\.]+|[<>]?[\d\.]+)\s*([LH]?)$"
        
        match = re.match(pattern, line)
        if match:
            test_name = match.group(1).strip()
            value = match.group(2).strip()
            units = match.group(3).strip()
            ref_range = match.group(4).strip()
            flag = match.group(5).strip() if match.group(5) else ""
            
            # Determine test type
            test_type = self._classify_test(test_name)
            
            return {
                "test_name": test_name,
                "value": value,
                "units": units,
                "reference_range": ref_range,
                "flag": flag,
                "test_type": test_type,
                "notes": ""
            }
        
        return None
    
    def _classify_test(self, test_name: str) -> str:
        """Classify test into a category based on name."""
        test_lower = test_name.lower()
        
        for category, pattern in self.test_type_patterns.items():
            if re.search(pattern, test_lower):
                return category
        
        return "other"


# Convenience function for use by other modules
def parse_quest_pdf(pdf_path: str) -> Dict[str, Any]:
    """Parse a Quest PDF and return structured lab results."""
    parser = QuestPDFParser()
    return parser.parse_pdf(pdf_path)
