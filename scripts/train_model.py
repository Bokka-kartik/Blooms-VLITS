"""Fine-tune bert-base-uncased on the labelled question bank.

    python scripts/train_model.py

Saves the model to fine_tuned_bert_bloom_taxonomy/ in the repo root. A GPU is used if available.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd  # noqa: E402
import torch  # noqa: E402
import transformers  # noqa: E402
from sklearn.model_selection import train_test_split  # noqa: E402
from torch.optim import AdamW  # noqa: E402
from torch.utils.data import DataLoader, Dataset  # noqa: E402
from transformers import BertForSequenceClassification, BertTokenizer  # noqa: E402

from blooms.bloom_levels import LEVELS, display_level  # noqa: E402
from blooms.paths import DATASET_DIR, MODEL_DIR  # noqa: E402

EPOCHS = 5
BATCH_SIZE = 16
LABEL_MAP = {level: i for i, level in enumerate(LEVELS)}

transformers.logging.set_verbosity_error()


class BloomTaxonomyDataset(Dataset):
    def __init__(self, dataframe, tokenizer, max_len=128):
        self.data = dataframe.reset_index(drop=True)
        self.tokenizer = tokenizer
        self.max_len = max_len

    def __len__(self):
        return len(self.data)

    def __getitem__(self, index):
        row = self.data.iloc[index]
        encoding = self.tokenizer(
            row["question"], max_length=self.max_len, padding="max_length", truncation=True,
            return_attention_mask=True, return_tensors="pt",
        )
        return {
            "input_ids": encoding["input_ids"].squeeze(),
            "attention_mask": encoding["attention_mask"].squeeze(),
            "labels": torch.tensor(LABEL_MAP[row["level"]], dtype=torch.long),
        }


def train_epoch(model, loader, optimizer, device):
    model.train()
    total = 0.0
    for batch in loader:
        optimizer.zero_grad()
        outputs = model(**{k: v.to(device) for k, v in batch.items()})
        outputs.loss.backward()
        optimizer.step()
        total += outputs.loss.item()
    return total / len(loader)


def main():
    df = pd.read_csv(DATASET_DIR / "total.csv")
    df["level"] = df["bloom_taxonomy_level"].map(display_level)
    unknown = df[df["level"] == ""]
    if len(unknown):
        print(f"Skipping {len(unknown)} rows with unrecognised labels: {sorted(unknown['bloom_taxonomy_level'].unique())}")
    df = df[df["level"] != ""]

    train_df, _ = train_test_split(df, test_size=0.2, random_state=42)
    tokenizer = BertTokenizer.from_pretrained("bert-base-uncased")
    loader = DataLoader(BloomTaxonomyDataset(train_df, tokenizer), batch_size=BATCH_SIZE, shuffle=True)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = BertForSequenceClassification.from_pretrained("bert-base-uncased", num_labels=len(LEVELS)).to(device)
    optimizer = AdamW(model.parameters(), lr=1e-5)

    for epoch in range(EPOCHS):
        print(f"Epoch {epoch + 1}/{EPOCHS}: train loss = {train_epoch(model, loader, optimizer, device):.4f}")

    model.save_pretrained(MODEL_DIR)
    tokenizer.save_pretrained(MODEL_DIR)
    print(f"Saved fine-tuned model to {MODEL_DIR}")


if __name__ == "__main__":
    main()
