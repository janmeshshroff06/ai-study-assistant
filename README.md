# Ai Study Assistant

Milestone 1 complete: document ingestion API.

## Milestone 1 Scope

- Upload PDF or text files.
- Extract readable text.
- Store uploaded document in an in-memory store.
- Retrieve uploaded document metadata and preview by `doc_id`.

## Backend Setup

```bash
python3 -m pip install -r backend/requirements-dev.txt
```

## Run API

```bash
uvicorn backend.app:app --reload --port 8000
```

## Available Endpoints

- `POST /api/upload`
- `GET /api/documents/{doc_id}`
- `GET /health`

## Run Tests

```bash
pytest backend/tests -q
```
