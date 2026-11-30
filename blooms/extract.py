"""Read questions out of uploaded .docx / .pdf files."""
from pathlib import Path

from blooms.question_text import parse_question_line

SUPPORTED_TYPES = ("docx", "pdf")


def _docx_lines(path: Path) -> list[str]:
    import docx

    return [p.text for p in docx.Document(str(path)).paragraphs]


def _pdf_lines(path: Path) -> list[str]:
    import pymupdf

    with pymupdf.open(str(path)) as doc:
        return [line for page in doc for line in page.get_text("text").splitlines()]


def extract_questions(path: str | Path) -> list[dict]:
    """Return [{"question": str, "difficulty": "Easy|Medium|Hard|Unknown"}, ...]."""
    path = Path(path)
    suffix = path.suffix.lower().lstrip(".")
    if suffix == "docx":
        lines = _docx_lines(path)
    elif suffix == "pdf":
        lines = _pdf_lines(path)
    else:
        raise ValueError(f"Unsupported file type '.{suffix}'. Use .docx or .pdf.")

    records = (parse_question_line(line) for line in lines if line.strip())
    return [r for r in records if r]
