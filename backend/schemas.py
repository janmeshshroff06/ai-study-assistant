from pydantic import BaseModel


class UploadResponse(BaseModel):
    doc_id: str
    file_name: str
    char_count: int


class DocumentResponse(BaseModel):
    doc_id: str
    user_id: str
    file_name: str
    char_count: int
    preview: str


class SummaryResponse(BaseModel):
    doc_id: str
    bullets: list[str]


class QuizQuestion(BaseModel):
    question: str
    answer: str
    topic: str


class QuizResponse(BaseModel):
    doc_id: str
    questions: list[QuizQuestion]
