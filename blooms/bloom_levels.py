"""The six Revised Bloom's Taxonomy levels and label normalization."""

LEVELS = ("Remember", "Understand", "Apply", "Analyze", "Evaluate", "Create")

DESCRIPTIONS = {
    "Remember": "Recall facts and basic concepts.",
    "Understand": "Explain ideas or concepts in your own words.",
    "Apply": "Use information in a new situation.",
    "Analyze": "Break information into parts and find relationships.",
    "Evaluate": "Justify a decision or judge a method.",
    "Create": "Produce new or original work.",
}

_BLOOM_LEVEL_ALIASES = {
    "remember": "remember",
    "remembering": "remember",
    "understand": "understand",
    "understanding": "understand",
    "understandinging": "understand",
    "apply": "apply",
    "applying": "apply",
    "analyze": "analyze",
    "analyzing": "analyze",
    "analyse": "analyze",
    "analysing": "analyze",
    "evaluate": "evaluate",
    "evaluating": "evaluate",
    "create": "create",
    "creating": "create",
}


def normalize_bloom_level(value: object) -> str:
    """Map any label variant ("Remembering ", "APPLY") to a lowercase canonical key."""
    if not isinstance(value, str):
        return ""
    normalized = " ".join(value.split()).casefold()
    return _BLOOM_LEVEL_ALIASES.get(normalized, normalized)


def display_level(value: object) -> str:
    """Canonical title-case level ("Remember"), or "" if it is not a Bloom level."""
    key = normalize_bloom_level(value)
    return key.title() if key.title() in LEVELS else ""
