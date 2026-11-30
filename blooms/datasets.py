"""Question banks: one CSV per subject in data/datasets/."""
import re
from pathlib import Path

import pandas as pd

from blooms.bloom_levels import LEVELS, display_level
from blooms import paths

COLUMNS = ["question", "bloom_taxonomy_level", "difficulty"]
_SAFE_SUBJECT = re.compile(r"^[\w][\w .&()+-]*$")


def clean_subject(subject: str) -> str:
    """Validate a subject name, since it becomes a file name."""
    subject = " ".join((subject or "").split())
    if not subject or not _SAFE_SUBJECT.match(subject) or ".." in subject:
        raise ValueError("Subject names can use letters, numbers, spaces and . & ( ) + - only.")
    return subject


def subject_path(subject: str, dataset_dir: Path | None = None) -> Path:
    return Path(dataset_dir or paths.DATASET_DIR) / f"{clean_subject(subject)}.csv"


def list_subjects(dataset_dir: Path | None = None) -> list[str]:
    return sorted((p.stem for p in Path(dataset_dir or paths.DATASET_DIR).glob("*.csv")), key=str.casefold)


def load_subject(subject: str, dataset_dir: Path | None = None) -> pd.DataFrame:
    """Load a bank with every expected column present. Missing file -> empty frame."""
    path = subject_path(subject, dataset_dir)
    df = pd.read_csv(path) if path.exists() else pd.DataFrame(columns=COLUMNS)
    for column in COLUMNS:
        if column not in df.columns:
            df[column] = "Unknown" if column == "difficulty" else ""
    return df


def append_questions(subject: str, rows: list[dict], dataset_dir: Path | None = None) -> Path:
    path = subject_path(subject, dataset_dir)
    path.parent.mkdir(parents=True, exist_ok=True)
    combined = pd.concat([load_subject(subject, dataset_dir), pd.DataFrame(rows, columns=COLUMNS)], ignore_index=True)
    combined.to_csv(path, index=False)
    return path


def delete_rows(subject: str, row_indices: list[int], dataset_dir: Path | None = None) -> int:
    df = load_subject(subject, dataset_dir)
    keep = df.drop(index=[i for i in row_indices if i in df.index])
    keep.to_csv(subject_path(subject, dataset_dir), index=False)
    return len(df) - len(keep)


def level_counts(df: pd.DataFrame) -> dict[str, int]:
    """How many questions the bank has per Bloom level (all six keys always present)."""
    counts = df["bloom_taxonomy_level"].map(display_level).value_counts()
    return {level: int(counts.get(level, 0)) for level in LEVELS}
