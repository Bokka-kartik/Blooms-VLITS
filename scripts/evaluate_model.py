"""Check the model against the labelled bank and report accuracy (needs the model).

    python scripts/evaluate_model.py [sample_size]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd  # noqa: E402

from blooms.bloom_levels import display_level  # noqa: E402
from blooms.classifier import classify_many  # noqa: E402
from blooms.paths import DATASET_DIR  # noqa: E402

if __name__ == "__main__":
    sample_size = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    df = pd.read_csv(DATASET_DIR / "total.csv")
    df = df.sample(min(sample_size, len(df)), random_state=42)
    df["expected"] = df["bloom_taxonomy_level"].map(display_level)
    df["predicted"] = classify_many(df["question"].tolist())

    accuracy = (df["expected"] == df["predicted"]).mean()
    print(f"Accuracy on {len(df)} questions: {accuracy:.1%}\n")
    print(pd.crosstab(df["expected"], df["predicted"], rownames=["expected"], colnames=["predicted"]))
    out = Path("evaluation_results.csv")
    df[["question", "expected", "predicted"]].to_csv(out, index=False)
    print(f"\nPer-question results saved to {out}")
