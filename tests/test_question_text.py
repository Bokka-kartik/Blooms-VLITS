import pytest

from blooms.question_text import parse_question_line, split_difficulty, strip_question_number


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("1) Define entropy", "Define entropy"),
        ("Q3. State Ohm's law", "State Ohm's law"),
        ("q 7: List the layers", "List the layers"),
        ("  10.   Explain caching  ", "Explain caching"),
    ],
)
def test_strips_leading_number_formats(raw, expected):
    assert strip_question_number(raw) == expected


@pytest.mark.parametrize(
    "text",
    [
        "Explain Newton's 3 laws of motion",
        "2023 was the year of the release. Discuss.",  # number not followed by . ) :
        "What is 2.5 times 4?",
    ],
)
def test_keeps_numbers_that_are_part_of_the_question(text):
    assert strip_question_number(text) == text


def test_only_first_number_is_removed():
    assert strip_question_number("1. Step 2. then 3.") == "Step 2. then 3."


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("Define Ohm's law. (Easy)", ("Define Ohm's law.", "Easy")),
        ("Explain a transformer [medium]", ("Explain a transformer", "Medium")),
        ("Design a rectifier HARD", ("Design a rectifier", "Hard")),
        ("Explain caching", ("Explain caching", "Unknown")),
        ("Why is this problem hardly solvable?", ("Why is this problem hardly solvable?", "Unknown")),
    ],
)
def test_split_difficulty(raw, expected):
    assert split_difficulty(raw) == expected


def test_parse_question_line_combines_both():
    assert parse_question_line("Q2) Explain TCP. (Hard)") == {"question": "Explain TCP.", "difficulty": "Hard"}


@pytest.mark.parametrize("line", ["", "   ", "12.", "---", "(Easy)"])
def test_lines_without_words_are_not_questions(line):
    assert parse_question_line(line) is None
