# Installation Guide

## Prerequisites

- Python 3.12+ (3.13 recommended)
- Node.js 20+ and npm
- Git

## 1) Clone Repository

```bash
git clone https://github.com/janmeshshroff06/ai-study-assistant.git
cd ai-study-assistant
```

## 2) Backend Setup (FastAPI)

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -r backend/requirements-dev.txt
```

Run backend:

```bash
python -m uvicorn backend.app:app --reload --port 8000
```

Why `python -m uvicorn`: this guarantees `uvicorn` runs from your active `.venv`.

Optional model-based summaries (Milestone 2):

```bash
python -m pip install transformers
USE_TRANSFORMERS=true python -m uvicorn backend.app:app --reload --port 8000
```

If `transformers` is not installed or fails to load, the app automatically uses heuristic summarization.

## 3) Frontend Setup (React + Vite)

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Milestone 5 workflow test:

- Upload a PDF/TXT from the UI.
- Confirm summary and quiz sections populate.
- Mark answers as correct/incorrect and submit.
- Confirm dashboard score/accuracy and recommendations update.

Frontend default URL:

- `http://127.0.0.1:5173`

Backend default URL:

- `http://127.0.0.1:8000`

## 4) Verify Backend

Health check:

```bash
curl http://127.0.0.1:8000/health
```

Upload test:

```bash
curl -X POST "http://127.0.0.1:8000/api/upload" \
  -F "user_id=demo-user" \
  -F "file=@README.md"
```

Summary test:

```bash
curl "http://127.0.0.1:8000/api/summary/<doc_id>"
```

Quiz generation test:

```bash
curl -X POST "http://127.0.0.1:8000/api/quiz/<doc_id>"
```

Quiz submission test:

```bash
curl -X POST "http://127.0.0.1:8000/api/quiz/submit" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "demo-user",
    "doc_id": "<doc_id>",
    "responses": [
      {"question": "q1", "topic": "recursion", "is_correct": false},
      {"question": "q2", "topic": "arrays", "is_correct": true}
    ]
  }'
```

Recommendations test:

```bash
curl "http://127.0.0.1:8000/api/recommendations/demo-user"
```

## 5) Run Tests

From repo root:

```bash
pytest backend/tests -q
```
