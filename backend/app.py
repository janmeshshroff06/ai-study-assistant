from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.routes.study import router as study_router


app = FastAPI(
    title="AI Study Assistant API",
    version="0.1.0",
    description="Backend API for document ingestion, summarization, quiz generation, and study recommendations.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(study_router, prefix="/api")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
