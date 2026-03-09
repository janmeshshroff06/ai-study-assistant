from __future__ import annotations

import io

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from PyPDF2 import PdfReader

from backend.database.store import QuizAttempt, store
from backend.ml_models.performance_model import rank_focus_topics
from backend.ml_models.quiz_generator import generate_quiz
from backend.ml_models.summarizer import summarizer
from backend.schemas import (
    DocumentResponse,
    QuizResponse,
    QuizSubmissionRequest,
    QuizSubmissionResponse,
    RecommendationItem,
    RecommendationResponse,
    SummaryResponse,
    UploadResponse,
)


router = APIRouter(tags=["study"])


def extract_text(file_name: str, file_bytes: bytes) -> str:
    if file_name.lower().endswith(".pdf"):
        reader = PdfReader(io.BytesIO(file_bytes))
        text = "\n".join((page.extract_text() or "") for page in reader.pages)
        return text.strip()
    return file_bytes.decode("utf-8", errors="ignore").strip()


@router.post("/upload", response_model=UploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    user_id: str = Form(default="demo-user"),
) -> UploadResponse:
    file_bytes = await file.read()
    file_name = file.filename or "uploaded.txt"
    text = extract_text(file_name, file_bytes)
    if not text:
        raise HTTPException(status_code=400, detail="Could not extract readable text from file.")

    doc_id = store.add_document(user_id=user_id, file_name=file_name, raw_text=text)
    return UploadResponse(doc_id=doc_id, file_name=file_name, char_count=len(text))


@router.get("/documents/{doc_id}", response_model=DocumentResponse)
def get_document(doc_id: str) -> DocumentResponse:
    document = store.get_document(doc_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found.")

    preview = document.raw_text[:280]
    return DocumentResponse(
        doc_id=document.id,
        user_id=document.user_id,
        file_name=document.file_name,
        char_count=len(document.raw_text),
        preview=preview,
    )


@router.get("/summary/{doc_id}", response_model=SummaryResponse)
def get_summary(doc_id: str) -> SummaryResponse:
    document = store.get_document(doc_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found.")

    if not document.summary:
        store.set_summary(doc_id, summarizer.summarize(document.raw_text, max_points=5))
        document = store.get_document(doc_id)
    bullets = document.summary if document else []
    return SummaryResponse(doc_id=doc_id, bullets=bullets)


@router.post("/quiz/submit", response_model=QuizSubmissionResponse)
def submit_quiz(payload: QuizSubmissionRequest) -> QuizSubmissionResponse:
    document = store.get_document(payload.doc_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found.")

    total = len(payload.responses)
    score = sum(1 for item in payload.responses if item.is_correct)
    accuracy = (score / total) if total else 0.0

    attempts = [
        QuizAttempt(
            user_id=payload.user_id,
            doc_id=payload.doc_id,
            topic=item.topic,
            is_correct=item.is_correct,
        )
        for item in payload.responses
    ]
    store.add_attempts(attempts)

    return QuizSubmissionResponse(score=score, total=total, accuracy=round(accuracy, 2))


@router.get("/recommendations/{user_id}", response_model=RecommendationResponse)
def get_recommendations(user_id: str) -> RecommendationResponse:
    topic_stats = store.topic_stats(user_id)
    ranked = rank_focus_topics(topic_stats, top_k=5, min_attempts=1)
    focus_topics = [RecommendationItem(**item) for item in ranked]
    return RecommendationResponse(user_id=user_id, focus_topics=focus_topics)


@router.post("/quiz/{doc_id}", response_model=QuizResponse)
def create_quiz(doc_id: str) -> QuizResponse:
    document = store.get_document(doc_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found.")

    questions = store.get_quiz(doc_id)
    if not questions:
        questions = generate_quiz(document.raw_text, num_questions=5)
        store.set_quiz(doc_id, questions)

    return QuizResponse(doc_id=doc_id, questions=questions)
