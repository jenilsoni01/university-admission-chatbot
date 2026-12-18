import os
from functools import lru_cache
from typing import Any, Dict

from transformers import pipeline

DEFAULT_MODEL_PATH = "suplex-city/intent_classifier"

LABEL_TO_INTENT = {
    "LABEL_0": "admission_process",
    "LABEL_1": "eligibility",
    "LABEL_2": "fees_info",
    "LABEL_3": "admission_dates",
    "LABEL_4": "user_info",
    "LABEL_5": "document_requirements",
    "LABEL_6": "evaluation_process",
    "LABEL_7": "contact_info",
    "LABEL_8": "scholarship_info",
    "LABEL_9": "technical_support",
    "LABEL_10": "academic_details",
    "LABEL_11": "campus_life",
}


@lru_cache(maxsize=1)
def get_intent_classifier():
    """Load and cache the Hugging Face text-classification pipeline."""
    model_path = os.getenv("INTENT_MODEL_PATH", DEFAULT_MODEL_PATH)
    return pipeline("text-classification", model=model_path)


def predict_intent(query: str) -> Dict[str, Any]:
    """Predict the intent label and confidence score for a user query."""
    classifier = get_intent_classifier()
    result = classifier(query)[0]
    label = result["label"]
    confidence = float(result["score"])

    intent_name = LABEL_TO_INTENT.get(label, label)
    return {"intent": intent_name, "confidence": confidence}
