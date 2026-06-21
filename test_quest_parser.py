"""
Test script for Quest PDF parser.
Validates parsing logic with mock Quest PDF data.
"""

import sys
import json
from pathlib import Path
from datetime import datetime

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from backend.extractors.quest_pdf_parser import QuestPDFParser


def create_mock_quest_text() -> str:
    """Create a mock Quest PDF text output for testing."""
    return """
QUEST DIAGNOSTICS RESULTS REPORT
Patient: John Doe
Test Date: 06/15/2024
Collected: 06/15/2024
Received: 06/16/2024

METABOLIC PANEL
Glucose                      95        mg/dL      70-100
Calcium                      9.2       mg/dL      8.5-10.2
Phosphorus                   3.5       mg/dL      2.5-4.5
Magnesium                    2.1       mg/dL      1.7-2.2
Sodium                       138       mEq/L      136-145
Potassium                    4.2       mEq/L      3.5-5.0
Chloride                     102       mEq/L      98-107
Bicarbonate                  24        mEq/L      23-29
BUN                          18        mg/dL      7-20
Creatinine                   0.9       mg/dL      0.7-1.3    L
Albumin                      3.8       g/dL       3.5-5.0
Total Protein                7.2       g/dL       6.0-8.3
AST                          22        U/L        10-40
ALT                          25        U/L        7-56
Alkaline Phosphatase         72        U/L        30-120
Bilirubin, Total             0.8       mg/dL      0.1-1.2

LIPID PANEL
Total Cholesterol            180       mg/dL      <200
LDL                          110       mg/dL      <100      H
HDL                          45        mg/dL      >40
Triglycerides                85        mg/dL      <150

CBC
WBC                          7.2       K/uL       4.5-11.0
RBC                          4.8       M/uL       4.5-5.5
Hemoglobin                   14.2      g/dL       13.5-17.5
Hematocrit                   42        %          41-53
MCV                          88        fL         80-100
Platelet                     220       K/uL       150-400

THYROID
TSH                          1.5       mIU/L      0.4-4.0
Free T4                      1.1       ng/dL      0.8-1.8
"""


def test_parser():
    """Test the Quest PDF parser with mock data."""
    parser = QuestPDFParser()
    
    # Parse mock text
    text = create_mock_quest_text()
    results = parser._parse_text(text)
    
    # Add metadata
    results["filename"] = "mock_quest_results.pdf"
    results["file_type"] = "quest_pdf"
    results["parsed_at"] = datetime.now().isoformat()
    
    # Display results
    print("=" * 80)
    print("QUEST PDF PARSER TEST RESULTS")
    print("=" * 80)
    print(f"\nFilename: {results['filename']}")
    print(f"File Type: {results['file_type']}")
    print(f"Test Date: {results['test_date']}")
    print(f"Parsed At: {results['parsed_at']}")
    print(f"\nTotal tests extracted: {len(results['results'])}")
    
    # Group by test type
    by_type = {}
    for result in results["results"]:
        test_type = result["test_type"]
        if test_type not in by_type:
            by_type[test_type] = []
        by_type[test_type].append(result)
    
    print("\nResults by test type:")
    print("-" * 80)
    for test_type in sorted(by_type.keys()):
        tests = by_type[test_type]
        print(f"\n{test_type.upper().replace('_', ' ')} ({len(tests)} tests):")
        for test in tests:
            flag_str = f" [{test['flag']}]" if test['flag'] else ""
            print(f"  {test['test_name']:30} {test['value']:>10} {test['units']:15} ({test['reference_range']}){flag_str}")
    
    # Show full JSON
    print("\n" + "=" * 80)
    print("FULL JSON OUTPUT:")
    print("=" * 80)
    print(json.dumps(results, indent=2))
    
    return results


if __name__ == "__main__":
    results = test_parser()
    
    # Save to file for inspection
    output_file = Path(__file__).parent / "test_quest_output.json"
    with open(output_file, "w") as f:
        json.dump(results, f, indent=2)
    
    print(f"\n✅ Test results saved to {output_file}")
