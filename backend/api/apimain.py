from fastapi import FastAPI, Query, UploadFile, File
from fastapi.responses import JSONResponse
from typing import Optional
import tempfile
import os
from pathlib import Path
from .record_store import RecordStore
from ..extractors.quest_pdf_parser import parse_quest_pdf
from ..json_store import add_file_metadata, load_index

app = FastAPI()
store = RecordStore()  # Automatically reads from file_index.json

@app.get("/records")
def get_records(
    start_date: Optional[str] = Query(None), 
    end_date: Optional[str] = Query(None)
) -> JSONResponse:
    records = store.load_records_in_range(start_date, end_date)
    return JSONResponse(content={"status": "success", "records": records})

@app.post("/parse-quest-pdf")
async def parse_quest_pdf_endpoint(file: UploadFile = File(...)) -> JSONResponse:
    """
    Upload a Quest Diagnostics PDF and extract lab results.
    Stores results in file_index.json for later retrieval.
    """
    try:
        # Save uploaded file to temp location
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
            contents = await file.read()
            tmp.write(contents)
            tmp_path = tmp.name
        
        # Parse PDF
        results = parse_quest_pdf(tmp_path)
        
        # Store metadata in index
        metadata = {
            "filename": file.filename,
            "file_type": "quest_pdf",
            "test_date": results.get("test_date"),
            "results": results.get("results", []),
            "parsed_at": results.get("parsed_at"),
            "error": results.get("error")
        }
        add_file_metadata(metadata)
        
        # Clean up temp file
        os.unlink(tmp_path)
        
        return JSONResponse(
            content={
                "status": "success",
                "message": f"Parsed {file.filename}",
                "data": metadata
            }
        )
    except Exception as e:
        return JSONResponse(
            content={"status": "error", "message": str(e)},
            status_code=400
        )

@app.get("/stored-results")
def get_stored_results() -> JSONResponse:
    """Retrieve all stored parsed results from file_index.json."""
    try:
        index = load_index()
        return JSONResponse(
            content={
                "status": "success",
                "count": len(index),
                "results": index
            }
        )
    except Exception as e:
        return JSONResponse(
            content={"status": "error", "message": str(e)},
            status_code=400
        )
