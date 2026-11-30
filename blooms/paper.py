"""Pick questions to match a Bloom distribution and write them to a .docx paper."""
import random
from datetime import datetime
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH

from blooms.bloom_levels import normalize_bloom_level
from blooms.datasets import clean_subject, load_subject, subject_path
from blooms import paths


def calculate_questions_per_bloom(num_questions: int, bloom_distribution: dict[str, float]) -> dict[str, int]:
    """Turn percentages into whole question counts that add up to num_questions."""
    exact = {bloom: pct / 100 * num_questions for bloom, pct in bloom_distribution.items()}
    counts = {bloom: int(value) for bloom, value in exact.items()}
    remaining = num_questions - sum(counts.values())
    # Give leftover questions to the levels that lost the most to rounding.
    for bloom in sorted(exact, key=lambda b: exact[b] - counts[b], reverse=True)[:remaining]:
        counts[bloom] += 1
    return counts


def generate_question_paper(
    topic: str,
    num_questions: int,
    total_marks: int,
    bloom_distribution: dict[str, float],
    *,
    dataset_dir: Path | None = None,
    output_dir: Path | None = None,
    rng: random.Random | None = None,
) -> Path:
    topic = clean_subject(topic)
    if not subject_path(topic, dataset_dir).exists():
        raise ValueError(f"No dataset found for topic: {topic}")
    df = load_subject(topic, dataset_dir)
    if df.empty:
        raise ValueError(f"No dataset found for topic: {topic}")

    rng = rng or random.Random()
    levels = df["bloom_taxonomy_level"].map(normalize_bloom_level)
    selected: list[str] = []
    for bloom, count in calculate_questions_per_bloom(num_questions, bloom_distribution).items():
        available = df.loc[levels == normalize_bloom_level(bloom), "question"].tolist()
        selected.extend(rng.sample(available, min(count, len(available))))

    if len(selected) < num_questions:
        raise ValueError(
            f"Only {len(selected)} questions match the requested Bloom distribution; "
            f"{num_questions} were requested."
        )
    rng.shuffle(selected)

    doc = Document()
    doc.add_heading(f"Question Paper: {topic}", level=1).alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph(f"Total Marks: {total_marks}").alignment = WD_ALIGN_PARAGRAPH.RIGHT
    doc.add_paragraph("Time: 3 Hours")
    doc.add_paragraph("")
    doc.add_paragraph("Instructions:")
    doc.add_paragraph("1. Attempt all questions")
    doc.add_paragraph("2. Read each question carefully before answering")
    doc.add_paragraph("")

    marks_each = total_marks // max(1, len(selected))
    for i, question in enumerate(selected, 1):
        para = doc.add_paragraph()
        para.add_run(f"{i}. ").bold = True
        para.add_run(f"{question} ")
        para.add_run(f"[{marks_each} Marks]").italic = True

    output_dir = Path(output_dir or paths.PAPERS_DIR)
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / f"{topic}_{datetime.now():%Y-%m-%d_%H%M%S}.docx"
    doc.save(path)
    return path


def read_paper(path: str | Path) -> list[str]:
    """Non-empty paragraphs of a generated paper, for in-app preview."""
    return [p.text for p in Document(str(path)).paragraphs if p.text.strip()]
