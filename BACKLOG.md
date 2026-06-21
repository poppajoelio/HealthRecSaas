# Project Backlog

## Overview
This backlog is derived from the attached design document in `HealthRecSaaS - LiteWeight - TechDocs.md` and the current repository status.

## Current state
- Backend exists with a partial implementation.
- `backend/main.py` provides a Flask upload endpoint.
- `backend/api/apimain.py` provides a FastAPI `/records` endpoint.
- `backend/json_store.py` and `backend/api/record_store.py` manage a JSON index of uploaded files.
- `backend/extractors/regex_extractor.py` is implemented.
- `backend/extractors/csv_parser.py`, `backend/extractors/ocr_google_vision.py`, `backend/mappers/health_mapper.py`, `backend/sheets_writer.py`, `backend/archive.py`, `backend/config.py` remain stubs.
- File adapter layer is not present.

## Priority backlog

### 1. Foundation

1. Unify API backend
   - Choose one framework: FastAPI is recommended.
   - Consolidate `backend/main.py` and `backend/api/apimain.py` into a single entrypoint.
   - Add `uvicorn` start script or CLI.
   - Acceptance: one server app starts and serves both upload and record endpoints.

2. Implement configuration and secrets management
   - Create `backend/config.py` for env-based settings.
   - Support Google OAuth credentials, Google Sheets OAuth, optional OpenAI key, and runtime flags.
   - Add `.env` example documentation in README or docs.
   - Acceptance: app loads settings from env vars and exposes them to components.

3. Build the file adapter layer
   - Add `backend/file_adapters/google_drive.py` for Drive file listing and download.
   - Add `backend/file_adapters/dropbox.py` as a stub for future integration.
   - Acceptance: backend can fetch files from Google Drive and pass contents downstream.

### 2. Core extraction and mapping

4. Implement extractor pipeline
   - Finish `backend/extractors/csv_parser.py` to parse CSV records.
   - Implement `backend/extractors/ocr_google_vision.py` to extract text via Google Vision.
   - Add support for a simple adapter on raw file type detection and dispatch.
   - Acceptance: the system can ingest CSV and image/PDF files and produce structured text or records.

5. Implement health mapper and canonical schema
   - Flesh out `backend/mappers/health_mapper.py` to normalize raw values into a standard schema.
   - Define schema fields: filename, source, patient id, timestamp, marker, value, unit, notes, extracted_by.
   - Acceptance: raw extracted data is converted to a consistent record format for storage and writing.

6. Implement Google Sheets writer
   - Implement `backend/sheets_writer.py` using Google Sheets API.
   - Support writing to a target sheet named `RECORDS` and creating header rows if needed.
   - Add retry/backoff and basic error handling.
   - Acceptance: processed records append to the user’s Google Sheet successfully.

### 3. Persistence, audit, archive

7. Harden storage and indexing
   - Keep `backend/json_store.py` as index manager or migrate to a simple SQLite store.
   - Add metadata fields: processed_at, status, sheet_url, archive_path.
   - Acceptance: processed state is durable and queryable.

8. Implement archiving and cleanup
   - Complete `backend/archive.py` to move processed files to an archive location.
   - Store archive metadata and optionally upload to Drive archive folder.
   - Acceptance: processed files are archived and not reprocessed.

9. Extend record API
   - Add query filters for markers, date ranges, and filename.
   - Improve `backend/api/record_store.py` with schema-aware filtering.
   - Acceptance: `/records` supports flexible filtering and returns normalized records.

### 4. Security, ops, and polish

10. Add auth and tenant separation
   - Protect endpoints with API key or OAuth-based access.
   - Add user scoping for separate Drive / Sheets credentials per customer.
   - Acceptance: unauthorized requests are rejected and data is scoped by user.

11. Logging, monitoring, and error handling
   - Add structured logging using `logging_utils.py`.
   - Record process steps, successes, and failures.
   - Acceptance: logs surface ingestion, mapping, write, and archive events.

12. Testing and documentation
   - Add unit tests for extractors, mapper, storage, and API endpoints.
   - Add integration tests for end-to-end processing with mocked Drive/Sheets.
   - Update README with setup and run instructions.
   - Acceptance: tests cover major components and docs explain installation and usage.

## Optional / future backlog

- Add frontend dashboard or `template_dashboard_sheet` support.
- Add multi-provider support: Dropbox, OneDrive, local watch folder.
- Add advanced AI-assisted extraction if OpenAI or LLM usage is allowed.
- Add data validation rules and health-specific clinical mapping.
- Add multi-region deployment and scaling support.
