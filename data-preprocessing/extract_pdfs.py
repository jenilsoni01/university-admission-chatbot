from pathlib import Path

import fitz

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
PDF_DIR = DATA_DIR / "pdfs"
OUTPUT_PATH = DATA_DIR / "raw_text.txt"


def extract_pdfs() -> None:
    """Extract text from all PDF files in data/pdfs into data/raw_text.txt."""
    if not PDF_DIR.exists():
        raise FileNotFoundError(f"PDF directory not found: {PDF_DIR}")

    all_text = []
    for pdf_path in sorted(PDF_DIR.glob("*.pdf")):
        with fitz.open(pdf_path) as doc:
            all_text.append("".join(page.get_text() for page in doc))

    OUTPUT_PATH.write_text("\n".join(all_text), encoding="utf-8")
    print(f"PDF text extracted and saved to {OUTPUT_PATH}")


if __name__ == "__main__":
    extract_pdfs()
