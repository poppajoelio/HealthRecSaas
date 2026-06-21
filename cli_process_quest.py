#!/usr/bin/env python
"""
CLI tool to process Quest PDF files and store results in JSON index.

Usage:
    python cli_process_quest.py <path_to_pdf>
    
    Will parse the PDF and store results in backend/file_index.json
"""

import sys
import json
from pathlib import Path
from datetime import datetime

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from backend.extractors.quest_pdf_parser import parse_quest_pdf
from backend.json_store import add_file_metadata, load_index


def process_quest_pdf(pdf_path: str):
    """Process a Quest PDF and store in JSON index."""
    pdf_path = Path(pdf_path)
    
    if not pdf_path.exists():
        print(f"❌ File not found: {pdf_path}")
        sys.exit(1)
    
    if pdf_path.suffix.lower() != ".pdf":
        print(f"❌ Not a PDF file: {pdf_path}")
        sys.exit(1)
    
    print(f"📄 Processing: {pdf_path.name}")
    print(f"   Size: {pdf_path.stat().st_size / 1024:.1f} KB")
    
    # Parse the PDF
    print("⏳ Parsing PDF...")
    results = parse_quest_pdf(str(pdf_path))
    
    if "error" in results:
        print(f"❌ Parsing error: {results['error']}")
        sys.exit(1)
    
    # Display results
    test_count = len(results.get("results", []))
    print(f"✅ Successfully parsed {test_count} tests")
    print(f"   Test date: {results.get('test_date', 'unknown')}")
    
    # Store in index
    print("💾 Storing in file_index.json...")
    add_file_metadata({
        "filename": pdf_path.name,
        "file_type": "quest_pdf",
        "test_date": results.get("test_date"),
        "results": results.get("results", []),
        "parsed_at": datetime.now().isoformat(),
    })
    
    print("✅ Stored successfully!")
    
    # Show summary
    print("\n" + "=" * 60)
    print("PARSED RESULTS SUMMARY")
    print("=" * 60)
    
    # Group by test type
    by_type = {}
    for test in results.get("results", []):
        test_type = test.get("test_type", "other")
        if test_type not in by_type:
            by_type[test_type] = []
        by_type[test_type].append(test)
    
    for test_type in sorted(by_type.keys()):
        tests = by_type[test_type]
        print(f"\n{test_type.upper().replace('_', ' ')}: {len(tests)} tests")
        for test in tests[:5]:  # Show first 5
            flag_str = f" [{test['flag']}]" if test['flag'] else ""
            print(f"  • {test['test_name']:28} {test['value']:>10} {test['units']:>12}{flag_str}")
        if len(tests) > 5:
            print(f"  ... and {len(tests) - 5} more")
    
    print("\n" + "=" * 60)
    print(f"All results stored in: backend/file_index.json")
    print("=" * 60)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python cli_process_quest.py <path_to_pdf>")
        print("\nExample:")
        print("  python cli_process_quest.py ~/Downloads/quest_results.pdf")
        sys.exit(1)
    
    process_quest_pdf(sys.argv[1])
