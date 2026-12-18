# University Admission Chatbot

An intelligent conversational assistant designed to automate and simplify access to university admission information. Using **Natural Language Processing (NLP)**, **Intent Classification**, **Structured Slot Extraction**, and **Retrieval-Augmented Generation (RAG)**, the chatbot answers student queries about admissions, fees, eligibility, scholarships, and courses.

---

## Key Features

- **Intent Classification:** Identifies the user's intent (e.g., `admission_process`, `fees_info`, `eligibility`, `scholarship_info`) using a fine-tuned DistilBERT model via Hugging Face Transformers.
- **Structured Slot Extraction:** Extracts key admission preferences (`course`, `percentage`, `location`, `college_name`, `budget`, etc.) into JSON using Google Gemini 2.5 Flash via LangChain.
- **Retrieval-Augmented Generation (RAG):** Extracts text (including OCR on embedded PDF images via Tesseract) from university admission documents, retrieves top-K relevant chunks with TF-IDF cosine similarity, and generates grounded responses with Gemini 2.5 Flash.
- **Persistent Session Management:** Tracks multi-turn slot collection, conversation logs, and predicted intents in MongoDB via an Express REST API.
- **Interactive Chat Interface:** Responsive React + Vite web interface for multi-turn student conversations.

---

## Project Structure

```text
University-Admission-Chatbot/
├── agent/                          # Python FastAPI NLP & RAG microservice
│   ├── admin_docs/                 # Reference admission PDFs for RAG
│   ├── app.py                      # FastAPI application entrypoint
│   ├── intent_model.py             # Hugging Face intent classifier
│   ├── intent_model_train.ipynb    # DistilBERT fine-tuning notebook
│   ├── llm_client.py               # Shared Gemini LLM client configuration
│   ├── rag_pipeline.py             # PDF/OCR extraction, TF-IDF retrieval & generation
│   ├── slot_model.py               # LLM-based structured slot extraction
│   ├── requirements.txt            # Python dependencies
│   └── .env.example                # Sample environment variables
├── backend/                        # Node.js + Express + MongoDB API server
│   ├── config/db.js                # MongoDB connection helper
│   ├── controllers/chat.controller.js
│   ├── models/session.model.js     # Mongoose session schema
│   ├── routes/chat.routes.js       # Chat REST endpoints
│   ├── services/                   # Agent API HTTP clients
│   ├── utils/slot.utils.js         # Slot ordering, prompts, and helpers
│   ├── package.json
│   ├── server.js
│   └── .env.example
├── frontend/                       # React + Vite web UI
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   └── main.jsx
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   └── .env.example
├── data/                           # Datasets and source PDFs
│   ├── pdfs/
│   ├── intent.csv
│   ├── cleaned_dataset.csv
│   ├── cleaned_text.txt
│   └── raw_text.txt
├── data-preprocessing/             # Scripts & notebook for dataset preparation
│   ├── data_cleaning.ipynb
│   ├── extract_faqs.py
│   └── extract_pdfs.py
├── .gitignore
└── README.md
```

---

## System Architecture

1. **Frontend (`frontend/`)**: Captures user messages and displays chatbot prompts and final RAG responses.
2. **Backend (`backend/`)**: Creates and persists user sessions in MongoDB, orchestrates multi-turn slot collection, and calls the AI agent endpoints.
3. **AI Agent (`agent/`)**:
   - `POST /extract_slots` — Extracts structured slot values from user responses.
   - `POST /predict_intent` — Classifies user intent once slots are complete.
   - `POST /query` — Retrieves relevant admission document chunks via TF-IDF + cosine similarity and generates a factual response with Gemini 2.5 Flash.

---

## Tech Stack

| Layer | Technologies |
|-------|--------------|
| **Frontend** | React 19, Vite, CSS3 |
| **Backend** | Node.js, Express, Mongoose, Axios |
| **AI / NLP Service** | Python, FastAPI, Uvicorn, LangChain, Google Gemini 2.5 Flash, Hugging Face Transformers |
| **Retrieval & OCR** | scikit-learn (TF-IDF + Cosine Similarity), PyPDF2, Pillow, Tesseract OCR |
| **Database** | MongoDB |

---

## Getting Started

### Prerequisites

- **Node.js** >= 18 and **npm**
- **Python** >= 3.10
- **MongoDB** (local instance or MongoDB Atlas URI)
- **Tesseract OCR** (optional, required only for OCR on scanned PDF images)
- **Google Gemini API Key**

### 1. Start the AI Agent (`agent/`)

```bash
cd agent
python -m venv venv
# Windows: venv\Scripts\activate | macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Set GOOGLE_API_KEY in .env
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

### 2. Start the Backend (`backend/`)

```bash
cd backend
npm install
cp .env.example .env
# Set MONGO_URI and AGENT_API_URL in .env
npm run dev
```

### 3. Start the Frontend (`frontend/`)

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

---

## API Endpoints (Backend)

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Health check |
| `POST` | `/api/chat/start` | Initialize or retrieve a chat session |
| `POST` | `/api/chat/message` | Process user message, update slots, or return RAG response |
| `POST` | `/api/chat/reset` | Reset an existing chat session |
| `GET` | `/api/chat/slots/:userId` | Retrieve collected slots for a user |
| `GET` | `/api/chat/logs/:userId` | Retrieve formatted conversation logs |
| `GET` | `/api/chat/intent/:userId` | Retrieve classified user intent |
