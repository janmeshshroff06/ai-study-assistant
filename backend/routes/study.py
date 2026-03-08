from __future__ import annotations

import io

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from PyPDF2 import PdfReader

from backend.database.store import store
from backend.schemas import DocumentResponse, UploadResponse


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
