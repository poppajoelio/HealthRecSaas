# pyright: reportMissingTypeStubs=false
import time
from pathlib import Path
from datetime import datetime
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileCreatedEvent, DirCreatedEvent
from json_store import load_index, add_file_metadata

# Set this to your test folder
from pathlib import Path
UPLOAD_DIR = Path("C:/Users/joel/My Drive/Health/HealthDataUploads/TestFolder")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# Check if a file is hidden on Windows  
# this uses ctypes to access the Windows API 
## WINDOWS ONLY ##
import ctypes
def is_hidden(filepath: Path) -> bool:
    try:
        attrs = ctypes.windll.kernel32.GetFileAttributesW(str(filepath))
        return attrs != -1 and bool(attrs & 2)  # FILE_ATTRIBUTE_HIDDEN = 2
    except Exception:
        return False
## WINDOWS ONLY ##

# Your other functions like extract_text_from_pdf(), process_file(), etc.
# Function to extract text from PDF files
## Requires PyMuPDF: pip install PyMuPDF
## Note: This function is only used for PDF files in the preanalyzer.
from pathlib import Path
import fitz  # PyMuPDF
from fitz import Page  # Add this import
def extract_text_from_pdf(file_path: Path) -> str:
    try:
        with fitz.open(file_path) as doc:
            return "\n".join([safe_get_text(page) for page in doc])
    except Exception as e:
        print(f"⚠️ Failed to extract text from PDF {file_path.name}: {e}")
        return ""

# Helper function to safely extract text from PDF pages
def safe_get_text(page: Page) -> str:
    try:
        return str(page.get_text())  # type: ignore
    except Exception as e:
        print(f"⚠️ Failed to extract text from page: {e}")
        return ""

# Ensure the upload directory exists #
JUNK_FILES = {"desktop.ini", "Thumbs.db", ".DS_Store"}

class FileWatcher(FileSystemEventHandler):
    def on_created(self, event: FileCreatedEvent | DirCreatedEvent):
        if event.is_directory:
            return
        self.process_file(Path(str(event.src_path)))

    def process_file(self, file_path: Path):
        if not file_path.is_file():
            return

        if is_hidden(file_path) or file_path.name in JUNK_FILES or file_path.name.endswith(".meta.json"):
            return

        index = load_index()
        if file_path.name in index:
            return

        stat = file_path.stat()
        birthtime = getattr(stat, "st_birthtime", None)
        created_timestamp = birthtime if isinstance(birthtime, (int, float)) else stat.st_ctime  # pyright: ignore[reportDeprecated]
        created_time = datetime.fromtimestamp(float(created_timestamp))

        metadata: dict[str, str | int | None] = {
            "filename": file_path.name,
            "filepath": str(file_path),
            "created": created_time.isoformat(),
            "extension": file_path.suffix,
            "size": file_path.stat().st_size,
            "ocr_text": None,
            "status": "new"
        }

        if file_path.suffix.lower() == ".pdf":
            text = extract_text_from_pdf(file_path)
            metadata["ocr_text"] = text
            metadata["status"] = "parsed" if text.strip() else "error"
        else:
            metadata["status"] = "skipped"

        add_file_metadata(metadata)
        print(f"✅ Processed: {file_path.name} → {metadata['status']}")

if __name__ == "__main__":
    event_handler = FileWatcher()
    observer = Observer()
    observer.schedule(event_handler, str(UPLOAD_DIR), recursive=False)
    observer.start()
    print(f"👀 Watching for new files in: {UPLOAD_DIR}")

    # Process any untracked files on startup
    existing_index = load_index()
    for file_path in UPLOAD_DIR.iterdir():
        if file_path.is_file() and not file_path.name.endswith(".meta.json"):
            if file_path.name not in existing_index:
                event_handler.process_file(file_path)

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()
