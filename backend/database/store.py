from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from uuid import uuid4


@dataclass
class Document:
    id: str
    user_id: str
    file_name: str
    raw_text: str
    summary: list[str] = field(default_factory=list)


@dataclass
class QuizAttempt:
    user_id: str
    doc_id: str
    topic: str
    is_correct: bool


class InMemoryStore:
    def __init__(self) -> None:
        self.documents: dict[str, Document] = {}
        self.quizzes: dict[str, list[dict[str, str]]] = {}
        self.attempts: list[QuizAttempt] = []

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

    def add_attempts(self, attempts: list[QuizAttempt]) -> None:
        self.attempts.extend(attempts)

    def topic_stats(self, user_id: str) -> dict[str, dict[str, float | int]]:
        stats: dict[str, dict[str, float | int]] = defaultdict(
            lambda: {"attempts": 0, "correct": 0}
        )
        for attempt in self.attempts:
            if attempt.user_id != user_id:
                continue
            stats[attempt.topic]["attempts"] += 1
            if attempt.is_correct:
                stats[attempt.topic]["correct"] += 1

        for topic, topic_stats in stats.items():
            attempts = int(topic_stats["attempts"])
            correct = int(topic_stats["correct"])
            topic_stats["accuracy"] = (correct / attempts) if attempts else 0.0
        return dict(stats)


store = InMemoryStore()
