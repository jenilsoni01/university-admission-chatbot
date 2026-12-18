from typing import Any, Dict

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from intent_model import predict_intent
from rag_pipeline import rag_pipeline
from slot_model import extract_slots

app = FastAPI(title="University Admission Chatbot API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class UserQuery(BaseModel):
    query: str


class RAGRequest(BaseModel):
    userId: str
    user_query: str
    slots: Dict[str, Any]
    intent: str
    logs: str


@app.post("/predict_intent")
def predict_intent_api(user_query: UserQuery) -> Dict[str, Any]:
    """Classify the user's intent from their query."""
    try:
        intent_result = predict_intent(user_query.query)
        return {"success": True, "intent": intent_result}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.post("/extract_slots")
def extract_slots_api(user_query: UserQuery) -> Dict[str, Any]:
    """Extract structured admission slots from a user query."""
    try:
        slots_result = extract_slots(user_query.query)
        return {"success": True, "slots": slots_result}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.post("/query")
def query_rag(payload: RAGRequest) -> Dict[str, Any]:
    """Generate a document-grounded answer using slots, intent, and logs."""
    try:
        session_data = {
            "slots": payload.slots,
            "intent": payload.intent,
            "logs": payload.logs,
        }
        response = rag_pipeline(payload.user_query, session_data)
        return {
            "userId": payload.userId,
            "answer": response["answer"],
            "context_used": response["context_used"],
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.get("/health")
def health_check() -> Dict[str, str]:
    """Health check endpoint."""
    return {"status": "ok"}
