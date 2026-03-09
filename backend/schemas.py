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


class QuizSubmissionItem(BaseModel):
    question: str
    topic: str
    is_correct: bool


class QuizSubmissionRequest(BaseModel):
    user_id: str
    doc_id: str
    responses: list[QuizSubmissionItem]


class QuizSubmissionResponse(BaseModel):
    score: int
    total: int
    accuracy: float


class RecommendationItem(BaseModel):
    topic: str
    accuracy: float
    attempts: int
    recommendation: str


class RecommendationResponse(BaseModel):
    user_id: str
    focus_topics: list[RecommendationItem]
