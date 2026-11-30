import random

import pandas as pd
import pytest
from docx import Document

from blooms.bloom_levels import LEVELS
from blooms.paper import calculate_questions_per_bloom, generate_question_paper, read_paper


@pytest.fixture
def dirs(tmp_path):
    (tmp_path / "datasets").mkdir()
    return {"dataset_dir": tmp_path / "datasets", "output_dir": tmp_path / "papers"}


def write_dataset(dirs, subject, per_level=5, labels=LEVELS):
    rows = [{"question": f"{label} question {i}", "bloom_taxonomy_level": label}
            for label in labels for i in range(per_level)]
    pd.DataFrame(rows).to_csv(dirs["dataset_dir"] / f"{subject}.csv", index=False)


def question_lines(path):
    return [p.text for p in Document(path).paragraphs if "Marks]" in p.text]


# --- calculate_questions_per_bloom -------------------------------------------------

@pytest.mark.parametrize("num_questions", [1, 7, 10, 13, 50])
def test_counts_always_sum_to_requested_total(num_questions):
    dist = {"Remember": 20, "Understand": 20, "Apply": 20, "Analyze": 15, "Evaluate": 15, "Create": 10}
    assert sum(calculate_questions_per_bloom(num_questions, dist).values()) == num_questions


def test_exact_split():
    assert calculate_questions_per_bloom(10, {"Remember": 50, "Apply": 50}) == {"Remember": 5, "Apply": 5}


def test_zero_percent_level_gets_no_questions():
    counts = calculate_questions_per_bloom(10, {"Remember": 34, "Understand": 33, "Apply": 33, "Create": 0})
    assert counts["Create"] == 0
    assert sum(counts.values()) == 10


def test_leftover_goes_to_largest_remainder():
    # 7 questions at 50/30/20 -> exact 3.5 / 2.1 / 1.4 -> floors 3/2/1, leftover goes to Remember (0.5)
    assert calculate_questions_per_bloom(7, {"Remember": 50, "Apply": 30, "Create": 20}) == {
        "Remember": 4, "Apply": 2, "Create": 1}


# --- generate_question_paper -------------------------------------------------------

def test_generates_docx_with_requested_number_of_questions(dirs):
    write_dataset(dirs, "Physics")
    path = generate_question_paper("Physics", 6, 60, {level: 100 / 6 for level in LEVELS}, **dirs)

    assert path.exists() and path.parent == dirs["output_dir"]
    lines = question_lines(path)
    assert len(lines) == 6
    assert all("[10 Marks]" in line for line in lines)


def test_header_shows_topic_and_total_marks(dirs):
    write_dataset(dirs, "Maths")
    path = generate_question_paper("Maths", 2, 20, {"Remember": 50, "Apply": 50}, **dirs)
    texts = read_paper(path)
    assert "Question Paper: Maths" in texts
    assert "Total Marks: 20" in texts


def test_respects_distribution(dirs):
    write_dataset(dirs, "Bio")
    path = generate_question_paper("Bio", 5, 50, {"Remember": 60, "Create": 40}, **dirs, rng=random.Random(1))
    lines = question_lines(path)
    assert sum("Remember question" in line for line in lines) == 3
    assert sum("Create question" in line for line in lines) == 2


def test_matches_dataset_label_variants(dirs):
    # The shipped dataset uses labels like "Understandinging" and "Remembering"
    write_dataset(dirs, "Mixed", per_level=3, labels=["Remembering", "Understandinging"])
    path = generate_question_paper("Mixed", 4, 40, {"Remember": 50, "Understand": 50}, **dirs)
    assert len(question_lines(path)) == 4


def test_missing_dataset_raises(dirs):
    with pytest.raises(ValueError, match="No dataset found"):
        generate_question_paper("NoSuchSubject", 5, 50, {"Remember": 100}, **dirs)


def test_not_enough_questions_raises(dirs):
    write_dataset(dirs, "Small", per_level=1)
    with pytest.raises(ValueError, match="Only 1 questions match"):
        generate_question_paper("Small", 5, 50, {"Remember": 100}, **dirs)


def test_rejects_path_like_topic(dirs):
    with pytest.raises(ValueError, match="Subject names"):
        generate_question_paper("../secrets", 1, 10, {"Remember": 100}, **dirs)
