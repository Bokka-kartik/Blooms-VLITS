import pytest

from blooms.bloom_levels import DESCRIPTIONS, LEVELS, display_level, normalize_bloom_level


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("REMEMBER", "remember"),
        ("  Applying  ", "apply"),
        ("Analyzing\n", "analyze"),
        ("Analyse", "analyze"),
        ("evaluate", "evaluate"),
        ("Creating", "create"),
    ],
)
def test_case_and_whitespace_insensitive(raw, expected):
    assert normalize_bloom_level(raw) == expected


@pytest.mark.parametrize("value", [None, 3, 4.5, float("nan"), ["Apply"]])
def test_non_string_values_return_empty(value):
    # pandas gives NaN for empty CSV cells; these must not crash or match a level
    assert normalize_bloom_level(value) == ""


def test_unknown_label_passes_through_normalized():
    assert normalize_bloom_level("Not  Classified") == "not classified"


@pytest.mark.parametrize("raw, expected", [("Understandinging", "Understand"), ("applying", "Apply"),
                                           ("Not Classified", ""), (None, "")])
def test_display_level(raw, expected):
    assert display_level(raw) == expected


def test_every_level_has_a_description():
    assert set(DESCRIPTIONS) == set(LEVELS)
