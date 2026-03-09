# AI Study Assistant

ML + Web app that helps students study smarter from notes, PDFs, and text.

## Project Status

1. Foundation (Done)
   - Repo initialized, first commit pushed.
   - Project scaffold started (`backend/`, `frontend/`, `datasets/`).
2. Milestone 1: Document Ingestion (Done)
   - Build `POST /upload` to accept PDF/TXT.
   - Extract text and store by `doc_id`.
   - Deliverable: upload works end-to-end.
3. Milestone 2: Summarization (Done)
   - Build `GET /summary/{doc_id}`.
   - Start with heuristic summary, optional Transformers toggle.
   - Deliverable: 3–5 clean bullet points.
4. Milestone 3: Quiz Generation (Done)
   - Build `POST /quiz/{doc_id}`.
   - Generate 5 questions + answers + topic tags.
   - Deliverable: quiz output tied to each document.
5. Milestone 4: Performance + Weak Topics (Done)
   - Build `POST /quiz/submit`.
   - Track topic accuracy per user.
   - Build `GET /recommendations/{user_id}`.
   - Deliverable: ranked weak-topic recommendations.
6. Milestone 5: Frontend Workflow (Done)
   - Upload page -> summary -> quiz -> submit -> dashboard.
   - Show accuracy + focus topics.
   - Deliverable: complete user flow from one screen.
7. Milestone 6: Production Polish
   - Add PostgreSQL, auth, tests, Docker, deployment.
   - Deliverable: portfolio-ready app with live URL + README demo.

## Current API (Milestone 4)

- `POST /api/upload`
- `GET /api/documents/{doc_id}`
- `GET /api/summary/{doc_id}`
- `POST /api/quiz/{doc_id}`
- `POST /api/quiz/submit`
- `GET /api/recommendations/{user_id}`
- `GET /health`

## Frontend Flow (Milestone 5)

1. Open the app at `http://127.0.0.1:5173`.
2. Enter a `user_id` and upload a PDF/TXT file.
3. Review generated summary bullets.
4. Mark quiz answers and submit quiz results.
5. View dashboard score, accuracy bar, and focus-topic recommendations.

## Installation

See [INSTALL.md](INSTALL.md) for full setup and run instructions.
