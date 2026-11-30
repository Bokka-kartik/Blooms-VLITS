import re

_QUESTION_NUMBER = re.compile(r"^\s*(?:q(?:uestion)?\s*)?\d+\s*[.):]\s*", re.IGNORECASE)
_DIFFICULTY = re.compile(r"\s*[(\[]?\s*(easy|medium|hard)\s*[)\]]?\s*$", re.IGNORECASE)


def strip_question_number(text: str) -> str:
    return _QUESTION_NUMBER.sub("", text, count=1).strip()


def split_difficulty(text: str) -> tuple[str, str]:
    """'Define X. (Easy)' -> ('Define X.', 'Easy'). Difficulty is 'Unknown' when absent."""
    match = _DIFFICULTY.search(text)
    if not match:
        return text.strip(), "Unknown"
    return text[: match.start()].strip(), match.group(1).capitalize()


def parse_question_line(line: str) -> dict | None:
    """Turn one raw line from an upload into a question record, or None if it isn't one."""
    question, difficulty = split_difficulty(line)
    question = strip_question_number(question)
    if not any(ch.isalpha() for ch in question):
        return None
    return {"question": question, "difficulty": difficulty}
