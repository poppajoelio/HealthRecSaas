# Vertical Slice: Quest PDF Parser

## Overview

This vertical slice implements end-to-end parsing of Quest Diagnostics PDF lab reports. Results are extracted and stored in `backend/file_index.json` for later retrieval.

## Components

### Quest PDF Parser (`backend/extractors/quest_pdf_parser.py`)
- Extracts lab results from Quest PDFs using PyMuPDF
- Parses text to identify:
  - Test name
  - Value
  - Units
  - Reference range
  - High/Low flag
  - Test type (metabolic panel, lipid panel, CBC, thyroid, etc.)
  - Test date

### API Endpoints (`backend/api/apimain.py`)
- `POST /parse-quest-pdf` - Upload and parse a Quest PDF file
- `GET /stored-results` - Retrieve all parsed results from JSON index
- `GET /records` - Query stored records by date range

### Storage (`backend/json_store.py`)
- Stores parsed results in `backend/file_index.json`
- Thread-safe with Lock
- Structure:
  ```json
  {
    "filename.pdf": {
      "filename": "filename.pdf",
      "file_type": "quest_pdf",
      "test_date": "2024-06-15",
      "results": [
        {
          "test_name": "Glucose",
          "value": "95",
          "units": "mg/dL",
          "reference_range": "70-100",
          "flag": "",
          "test_type": "metabolic_panel"
        },
        ...
      ],
      "parsed_at": "2026-06-19T10:00:00"
    }
  }
  ```

## Quick Start

### 1. Install Dependencies

The required packages are already in `requirements.txt`. Ensure PyMuPDF is installed:

```bash
pip install pymupdf
```

### 2. Run the API Server

```bash
python run_server.py
```

Server starts at `http://localhost:8000`

API docs available at `http://localhost:8000/docs`

### 3. Upload and Parse a Quest PDF

Using `curl`:
```bash
curl -X POST "http://localhost:8000/parse-quest-pdf" \
  -F "file=@/path/to/quest_results.pdf"
```

Using Python:
```python
import requests

with open("quest_results.pdf", "rb") as f:
    response = requests.post(
        "http://localhost:8000/parse-quest-pdf",
        files={"file": f}
    )
    print(response.json())
```

### 4. Retrieve Parsed Results

```bash
# Get all stored results
curl "http://localhost:8000/stored-results"

# Get records with date filter (if implemented)
curl "http://localhost:8000/records?start_date=2024-06-01&end_date=2024-06-30"
```

### 5. Using the CLI Tool

Process a PDF directly and store in JSON:

```bash
python cli_process_quest.py /path/to/quest_results.pdf
```

Output shows:
- Extracted test count
- Test date
- Results grouped by test type
- Storage location (backend/file_index.json)

## Testing

Run the parser test with mock data:

```bash
python test_quest_parser.py
```

This displays:
- Mock Quest PDF results
- Extracted tests by category
- Full JSON output
- Saves results to `test_quest_output.json`

## JSON Output Example

```json
{
  "filename": "quest_results.pdf",
  "file_type": "quest_pdf",
  "test_date": "2024-06-15",
  "results": [
    {
      "test_name": "Glucose",
      "value": "95",
      "units": "mg/dL",
      "reference_range": "70-100",
      "flag": "",
      "test_type": "metabolic_panel",
      "notes": ""
    },
    {
      "test_name": "Total Cholesterol",
      "value": "180",
      "units": "mg/dL",
      "reference_range": "<200",
      "flag": "",
      "test_type": "lipid_panel",
      "notes": ""
    }
  ],
  "parsed_at": "2026-06-19T10:15:23.456789"
}
```

## Supported Test Types

The parser automatically classifies tests into categories:
- `metabolic_panel` - glucose, calcium, electrolytes, kidney/liver function
- `lipid_panel` - cholesterol, HDL, LDL, triglycerides
- `cbc` - white blood cells, red blood cells, hemoglobin, platelets
- `thyroid` - TSH, T3, T4
- `liver_function` - liver enzymes, bilirubin, albumin
- `renal` - kidney function markers
- `other` - unclassified tests

## Known Limitations

1. **PDF Format Assumptions**: Parser assumes standard Quest lab report format. Non-standard layouts may not parse correctly.
2. **Text Extraction**: Relies on PyMuPDF text extraction, which works best for text-based PDFs (not scanned images).
3. **Date Parsing**: Handles common date formats; edge cases may be missed.
4. **Flag Parsing**: Simple H/L flag detection; complex flags may not be captured.

## Future Enhancements (Post Vertical Slice)

- Support OCR for scanned PDFs
- Add AI-assisted PDF layout recognition (Claude Vision, etc.)
- Support multiple provider formats (LabCorp, Cleveland Clinic, etc.)
- PostgreSQL backend for larger datasets
- Google Sheets sync via AppScript
- Web UI dashboard

## File Structure

```
HealthRecSaaS/
├── backend/
│   ├── extractors/
│   │   ├── quest_pdf_parser.py  ← Main parser
│   │   └── ...
│   ├── api/
│   │   ├── apimain.py            ← API endpoints
│   │   └── record_store.py
│   ├── json_store.py             ← Storage layer
│   └── file_index.json           ← Parsed results
├── run_server.py                 ← FastAPI server
├── cli_process_quest.py          ← CLI tool
├── test_quest_parser.py          ← Test with mock data
└── requirements.txt
```

## Troubleshooting

**ImportError: No module named 'fitz'**
- Install PyMuPDF: `pip install pymupdf`

**PDF parsing returns no results**
- Check if PDF format matches standard Quest report structure
- Run `test_quest_parser.py` to verify parser logic
- Check raw PDF text extraction works (see `parse_pdf` method)

**File not found in file_index.json**
- Verify `backend/file_index.json` exists
- Check file permissions on the JSON file

## Next Steps

1. Test with real Quest PDF files
2. Refine regex patterns based on actual PDF formats
3. Add support for additional lab providers
4. Build AppScript for Google Sheets sync
5. Migrate to PostgreSQL backend
6. Add web UI for dashboard
