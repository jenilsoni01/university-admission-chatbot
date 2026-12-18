import json
import os
from functools import lru_cache
from io import BytesIO
from pathlib import Path
from typing import Any, Dict, List

import pytesseract
from PIL import Image
from PyPDF2 import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from llm_client import get_gemini_llm

TOP_K = 3
DEFAULT_DOCS_DIR = Path(__file__).resolve().parent / "admin_docs"
DEFAULT_WINDOWS_TESSERACT = Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe")


def _configure_tesseract() -> None:
    """Configure Tesseract binary path from env or standard Windows location."""
    tesseract_cmd = os.getenv("TESSERACT_CMD")
    if tesseract_cmd:
        pytesseract.pytesseract.tesseract_cmd = tesseract_cmd
    elif os.name == "nt" and DEFAULT_WINDOWS_TESSERACT.exists():
        pytesseract.pytesseract.tesseract_cmd = str(DEFAULT_WINDOWS_TESSERACT)


_configure_tesseract()


def extract_text_from_pdf(pdf_path: Path) -> str:
    """Extract text from PDF pages."""
    reader = PdfReader(str(pdf_path))
    return "".join(page.extract_text() or "" for page in reader.pages)


def extract_text_from_images_in_pdf(pdf_path: Path) -> str:
    """Extract text via OCR from images embedded in PDF pages."""
    reader = PdfReader(str(pdf_path))
    extracted: List[str] = []

    for page in reader.pages:
        images = getattr(page, "images", [])
        if isinstance(images, dict):
            images = images.values()
        for image_file in images:
            try:
                image = Image.open(BytesIO(image_file.data))
                extracted.append(pytesseract.image_to_string(image))
            except Exception:
                continue

    return "\n".join(extracted)


def extract_all_admin_docs_text() -> str:
    """Extract text from all PDF files in the admin docs directory."""
    docs_dir = Path(os.getenv("ADMIN_DOCS_PATH", DEFAULT_DOCS_DIR))
    if not docs_dir.exists():
        return ""

    sections: List[str] = []
    for path in sorted(docs_dir.iterdir()):
        if path.is_file() and path.suffix.lower() == ".pdf":
            sections.append(extract_text_from_pdf(path))
            sections.append(extract_text_from_images_in_pdf(path))

    return "\n".join(sections)


def chunk_text(text: str, chunk_size: int = 500) -> List[str]:
    """Split text into chunks of roughly chunk_size words."""
    words = text.split()
    return [
        " ".join(words[i : i + chunk_size])
        for i in range(0, len(words), chunk_size)
    ]


@lru_cache(maxsize=1)
def get_admin_doc_chunks() -> List[str]:
    """Extract and cache chunked text from admin PDF documents."""
    admin_text = extract_all_admin_docs_text()
    return chunk_text(admin_text)


def retrieve_top_k_chunks(
    question: str, chunks: List[str], k: int = TOP_K
) -> List[str]:
    """Retrieve top-k relevant chunks based on TF-IDF cosine similarity."""
    if not chunks or not question.strip():
        return []

    vectorizer = TfidfVectorizer()
    vectors = vectorizer.fit_transform([question] + chunks)
    sim_scores = cosine_similarity(vectors[0:1], vectors[1:]).flatten()
    top_count = min(k, len(chunks))
    top_indices = sim_scores.argsort()[-top_count:][::-1]
    return [chunks[i] for i in top_indices]


def query_gemini_model(context: str) -> str:
    """Query the Gemini LLM with the assembled RAG context."""
    llm = get_gemini_llm()
    messages = [
        (
            "system",
            "You are a helpful university admission assistant. Answer accurately based on the provided context.",
        ),
        ("human", context),
    ]
    ai_msg = llm.invoke(messages)
    return ai_msg.content if isinstance(ai_msg.content, str) else str(ai_msg.content)


def rag_pipeline(user_query: str, session_data: Dict[str, Any]) -> Dict[str, Any]:
    """Run the RAG pipeline using session slots, intent, logs, and admin docs."""
    slots = session_data.get("slots", {})
    logs = session_data.get("logs", "")
    intent = session_data.get("intent", "")

    chunks = get_admin_doc_chunks()
    top_chunks = retrieve_top_k_chunks(user_query, chunks, k=TOP_K)
    admin_context = "\n\n".join(top_chunks)

    combined_context = {
        "user_query": user_query,
        "slots": slots,
        "logs": logs,
        "intent": intent,
        "admin_docs": admin_context,
    }

    answer = query_gemini_model(json.dumps(combined_context))
    return {"answer": answer, "context_used": combined_context}
