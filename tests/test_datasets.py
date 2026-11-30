import pandas as pd
import pytest

from blooms import datasets


@pytest.fixture
def ddir(tmp_path):
    return tmp_path


@pytest.mark.parametrize("name", ["Physics", "Maths 3", "C++ (R20)", "BDA & ML", "  Data   Mining "])
def test_clean_subject_accepts_normal_names(name):
    assert datasets.clean_subject(name) == " ".join(name.split())


@pytest.mark.parametrize("name", ["", "   ", "../etc", "a/b", "a\\b", ".hidden", "x..y"])
def test_clean_subject_rejects_unsafe_names(name):
    with pytest.raises(ValueError):
        datasets.clean_subject(name)


def test_append_creates_then_extends(ddir):
    datasets.append_questions("Physics", [{"question": "Q1", "bloom_taxonomy_level": "Apply", "difficulty": "Easy"}],
                              ddir)
    datasets.append_questions("Physics", [{"question": "Q2", "bloom_taxonomy_level": "Create",
                                           "difficulty": "Hard"}], ddir)
    df = datasets.load_subject("Physics", ddir)
    assert df["question"].tolist() == ["Q1", "Q2"]
    assert datasets.list_subjects(ddir) == ["Physics"]


def test_load_adds_missing_difficulty_column(ddir):
    # The bundled total.csv has no difficulty column
    pd.DataFrame({"question": ["Q"], "bloom_taxonomy_level": ["Apply"]}).to_csv(ddir / "total.csv", index=False)
    df = datasets.load_subject("total", ddir)
    assert list(df.columns) == datasets.COLUMNS
    assert df.loc[0, "difficulty"] == "Unknown"


def test_load_missing_subject_is_empty(ddir):
    assert datasets.load_subject("Nope", ddir).empty


def test_delete_rows(ddir):
    rows = [{"question": f"Q{i}", "bloom_taxonomy_level": "Apply", "difficulty": "Easy"} for i in range(4)]
    datasets.append_questions("Bio", rows, ddir)
    assert datasets.delete_rows("Bio", [1, 3, 99], ddir) == 2
    assert datasets.load_subject("Bio", ddir)["question"].tolist() == ["Q0", "Q2"]


def test_list_subjects_sorted_case_insensitive(ddir):
    for name in ["maths", "Biology", "chem"]:
        (ddir / f"{name}.csv").write_text("question,bloom_taxonomy_level\n")
    assert datasets.list_subjects(ddir) == ["Biology", "chem", "maths"]


def test_level_counts_normalizes_and_fills_all_levels():
    df = pd.DataFrame({"bloom_taxonomy_level": ["Remembering", "Remember", "Understandinging", "junk", None]})
    counts = datasets.level_counts(df)
    assert counts == {"Remember": 2, "Understand": 1, "Apply": 0, "Analyze": 0, "Evaluate": 0, "Create": 0}


def test_bundled_total_dataset_is_usable():
    df = datasets.load_subject("total")
    counts = datasets.level_counts(df)
    assert len(df) > 500
    assert all(counts[level] > 0 for level in counts), counts
