"""Fine-tuned BERT Bloom's Taxonomy classifier. The model loads lazily on first use."""
from functools import lru_cache
from pathlib import Path

from blooms.bloom_levels import LEVELS
from blooms.paths import MODEL_DIR


def model_available(model_dir: Path = MODEL_DIR) -> bool:
    return (Path(model_dir) / "config.json").exists()


@lru_cache(maxsize=1)
def _load(model_dir: str):
    import torch
    from transformers import BertForSequenceClassification, BertTokenizer

    model = BertForSequenceClassification.from_pretrained(model_dir)
    tokenizer = BertTokenizer.from_pretrained(model_dir)
    model.to(torch.device("cpu"))
    model.eval()
    return model, tokenizer


def classify_many(questions: list[str], batch_size: int = 16, on_progress=None) -> list[str]:
    """Classify questions in batches. on_progress(done, total) is called after each batch."""
    if not model_available():
        raise FileNotFoundError(f"Model not found in '{MODEL_DIR.name}/'. See README > Model Setup.")

    import torch

    model, tokenizer = _load(str(MODEL_DIR))
    labels: list[str] = []
    for start in range(0, len(questions), batch_size):
        batch = questions[start : start + batch_size]
        inputs = tokenizer(batch, return_tensors="pt", truncation=True, padding=True, max_length=128)
        with torch.no_grad():
            predicted = torch.argmax(model(**inputs).logits, dim=1).tolist()
        labels.extend(LEVELS[i] for i in predicted)
        if on_progress:
            on_progress(len(labels), len(questions))
    return labels


def classify_question(question: str) -> str:
    return classify_many([question])[0]
