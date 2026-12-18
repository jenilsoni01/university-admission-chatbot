import re
from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
INPUT_PATH = DATA_DIR / "cleaned_text.txt"
OUTPUT_PATH = DATA_DIR / "cleaned_dataset.csv"


def extract_faqs() -> None:
    """Parse question-answer pairs from cleaned_text.txt into cleaned_dataset.csv."""
    text = INPUT_PATH.read_text(encoding="utf-8")
    lines = [line.strip() for line in text.splitlines() if line.strip()]

    faqs = []
    current_q = None
    current_a = []

    for line in lines:
        if re.match(r"(?i)^q[:\-–. ]", line) or line.endswith("?"):
            if current_q and current_a:
                faqs.append({"question": current_q, "answer": " ".join(current_a).strip()})
                current_a = []
            current_q = re.sub(r"(?i)^q[:\-–. ]", "", line).strip()
        elif re.match(r"(?i)^a[:\-–. ]", line):
            continue
        else:
            current_a.append(line)

    if current_q and current_a:
        faqs.append({"question": current_q, "answer": " ".join(current_a).strip()})

    pd.DataFrame(faqs).to_csv(OUTPUT_PATH, index=False)
    print(f"Extracted {len(faqs)} FAQ pairs and saved to {OUTPUT_PATH}")


if __name__ == "__main__":
    extract_faqs()
