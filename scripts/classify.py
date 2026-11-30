"""Classify questions from the command line (needs the model).

    python scripts/classify.py "Explain the working of a transformer."
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from blooms.classifier import classify_many  # noqa: E402

if __name__ == "__main__":
    questions = sys.argv[1:] or ["What is the capital of France?"]
    for question, level in zip(questions, classify_many(questions)):
        print(f"{level:<11} {question}")
