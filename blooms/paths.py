"""Every on-disk location the app uses, resolved from the repo root (not the CWD)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = ROOT / "data"
DATASET_DIR = DATA_DIR / "datasets"   # one <Subject>.csv per question bank
UPLOADS_DIR = DATA_DIR / "uploads"    # original files admins uploaded
PAPERS_DIR = DATA_DIR / "papers"      # generated .docx question papers
DB_PATH = DATA_DIR / "app.db"         # users + upload / paper history (git-ignored)

MODEL_DIR = ROOT / "fine_tuned_bert_bloom_taxonomy"
MODEL_DOWNLOAD_URL = "https://drive.google.com/drive/folders/1-gOBLCihfu37dRkehKQCXRUwhLKZRuyH?usp=sharing"


def ensure_dirs() -> None:
    for folder in (DATASET_DIR, UPLOADS_DIR, PAPERS_DIR):
        folder.mkdir(parents=True, exist_ok=True)


def to_relative(path: Path) -> str:
    """Store paths relative to ROOT so the database survives moving the repo."""
    try:
        return Path(path).resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return str(path)


def from_relative(stored: str) -> Path:
    path = Path(stored)
    return path if path.is_absolute() else ROOT / path
