from __future__ import annotations

from dataclasses import dataclass, field
from uuid import uuid4


@dataclass
class Document:
    id: str
    user_id: str
    file_name: str
    raw_text: str
    summary: list[str] = field(default_factory=list)

class InMemoryStore:
    def __init__(self) -> None:
        self.documents: dict[str, Document] = {}
        self.quizzes: dict[str, list[dict[str, str]]] = {}

    def add_document(self, user_id: str, file_name: str, raw_text: str) -> str:
        doc_id = str(uuid4())
        self.documents[doc_id] = Document(
            id=doc_id,
            user_id=user_id,
            file_name=file_name,
            raw_text=raw_text,
        )
        return doc_id

    def get_document(self, doc_id: str) -> Document | None:
        return self.documents.get(doc_id)

    def set_summary(self, doc_id: str, bullets: list[str]) -> None:
        document = self.documents.get(doc_id)
        if document:
            document.summary = bullets

    def set_quiz(self, doc_id: str, questions: list[dict[str, str]]) -> None:
        self.quizzes[doc_id] = questions

    def get_quiz(self, doc_id: str) -> list[dict[str, str]]:
        return self.quizzes.get(doc_id, [])


store = InMemoryStore()
