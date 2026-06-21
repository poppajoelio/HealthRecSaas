# Technical Design

## Purpose
This document defines the implementation plan for the Health Record Sync SaaS platform, based on the attached lightweight architecture doc and the current project codebase.

## Current implementation state
- Backend exists in `backend/` with partial modules.
- `backend/main.py`: Flask upload endpoint.
- `backend/api/apimain.py`: FastAPI `/records` endpoint.
- `backend/json_store.py` and `backend/api/record_store.py`: JSON index and record retrieval.
- `backend/extractors/regex_extractor.py`: implemented with canonical marker patterns.
- Several components remain stubs: file adapters, CSV/OCR extractors, mapper, sheets writer, archive, config.

## Target architecture

```
User Upload Folder (Google Drive / local)
          |
    File Adapter Layer
   (Google Drive, Dropbox, local)
          |
  Parser & Extractor Layer
   (OCR, CSV, regex, OpenAI optional)
          |
   Data Mapper / Formatter
   (Normalize into standard schema)
          |
 Google Sheets Writer Layer
   (Append to RECORDS sheet)
          |
 File Archiver / Logs / Index
```

## Components

### 1. API backend
- Use FastAPI as the main entrypoint for all HTTP operations.
- Expose:
  - `POST /upload-records` or `POST /process-file`
  - `GET /records`
  - optional admin/status endpoints.
- Run with Uvicorn in dev and production.

### 2. Configuration
- Implement `backend/config.py`.
- Load from environment variables and optional `.env`.
- Required settings:
  - `GOOGLE_APPLICATION_CREDENTIALS`
  - `GOOGLE_SHEETS_SPREADSHEET_ID`
  - `GOOGLE_DRIVE_FOLDER_ID` or equivalent.
  - `OPENAI_API_KEY` (optional).
  - `API_KEY` or auth token config.
  - `ARCHIVE_FOLDER_PATH`.

### 3. File adapter layer
- `backend/file_adapters/google_drive.py`
  - Connect to Google Drive using OAuth/service account.
  - List files in a configured folder.
  - Download files for processing.
- `backend/file_adapters/dropbox.py`
  - Placeholder for cloud provider expansion.

### 4. Extractor layer
- `backend/extractors/ocr_google_vision.py`
  - Convert images/PDFs to text via Google Vision API.
- `backend/extractors/csv_parser.py`
  - Parse CSVs and emit row-level record objects.
- `backend/extractors/regex_extractor.py`
  - Extract biomarker values from text using canonical regex patterns.
- Extraction orchestration:
  - Determine file type and route file to the correct extractor.
  - Merge outputs into a normalized intermediate structure.

### 5. Data mapping
- `backend/mappers/health_mapper.py`
- Normalize extracted data into a canonical health record schema.
- Example schema fields:
  - `filename`, `source`, `patient_id`, `record_date`, `marker`, `value`, `unit`, `notes`, `created_at`, `extracted_by`.
- Validate fields and map vendor-specific labels to canonical biomarker names.

### 6. Google Sheets writer
- `backend/sheets_writer.py`
- Use Google Sheets API to append normalized rows into a `RECORDS` sheet.
- Create header row if missing.
- Handle batch writes, retries, and partial failures.

### 7. Archiving and persistence
- `backend/archive.py`
  - Move processed files into a completed/archive folder.
  - Mark files as processed in `backend/file_index.json`.
- `backend/json_store.py`
  - Manage state for file metadata and process status.
  - Consider evolving to SQLite if index size grows.
- `backend/api/record_store.py`
  - Query records from stored data.
  - Current record rehydration uses OCR text and regex extraction.

## Data flow
1. User places files in a connected folder or uploads via API.
2. Backend adapter downloads the file.
3. Extractor layer processes the file by type.
4. Mapper normalizes extracted information into canonical records.
5. Google Sheets writer appends records to the target sheet.
6. Archiver moves the processed file and stores metadata.

## Design choices

### FastAPI over Flask
- FastAPI offers automatic validation, async support, and easier request modeling.
- Keep the current FastAPI `backend/api/apimain.py` and integrate upload endpoint here.

### JSON index vs database
- Current JSON index is acceptable for a lightweight prototype.
- If the project scales, migrate `file_index.json` to SQLite or a small document DB.

### OAuth and credentials
- Use Google service account credentials for Drive/Sheets access where possible.
- For user-scoped access, implement OAuth flows or token refresh logic.

### OpenAI / AI-assisted extraction
- `openai` may be used only if allowed by privacy policy; otherwise prefer deterministic OCR + regex.

## Non-functional requirements
- Security: protect all endpoints and guard sensitive health data.
- Reliability: retry transient API failures and do not drop records silently.
- Observability: log processing steps, errors, and sheet writes.
- Extensibility: design adapters for new file providers.

## Implementation roadmap

### Phase 1: Stabilize core backend
- Consolidate API server.
- Implement config management.
- Add file adapter and extractor dispatch.
- Add basic Sheets write flow.
- Store process metadata.

### Phase 2: Complete ingestion and normalization
- Implement OCR and CSV extraction.
- Implement canonical mapper.
- Add archive and status tracking.
- Add record query filters.

### Phase 3: Hardening and delivery
- Add authentication and user scoping.
- Add unit/integration tests.
- Add structured logging and deployment docs.
- Add README and usage examples.

## Gaps and risks
- No current Drive/Sheets integration code present.
- No auth or tenant isolation.
- File adapter layer is missing entirely.
- Stubs remain for major processing stages.
- HIPAA/data privacy requirements are unspecified and must be validated before production.

## Token cost estimate
- Backlog + tech design generation: ~2,000 tokens.
- Implementing the core system from current state: roughly 15,000–25,000 tokens of iterative LLM work.
- Full end-to-end implementation with testing and polish: roughly 25,000–40,000 tokens, depending on review cycles and complexity.

## Recommended next deliverables
- `backend/app.py`: combined FastAPI server.
- `backend/config.py`: env config loader.
- `backend/file_adapters/google_drive.py`.
- `backend/extractors/csv_parser.py` and `backend/extractors/ocr_google_vision.py`.
- `backend/mappers/health_mapper.py`.
- `backend/sheets_writer.py`.
- `backend/archive.py`.
- Add tests and update README.
