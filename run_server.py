#!/usr/bin/env python
"""
Quick start script for the Health Record Sync SaaS API server.

Usage:
    python run_server.py
    
    Server will start on http://localhost:8000
    API docs at http://localhost:8000/docs
"""

import uvicorn
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent / "backend"))

if __name__ == "__main__":
    print("🚀 Starting Health Record Sync SaaS API...")
    print("   Docs: http://localhost:8000/docs")
    print("   Endpoints:")
    print("     POST /parse-quest-pdf - Upload and parse Quest PDF")
    print("     GET  /records - Retrieve stored records")
    print("     GET  /stored-results - View all parsed results")
    print()
    
    uvicorn.run(
        "api.apimain:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
