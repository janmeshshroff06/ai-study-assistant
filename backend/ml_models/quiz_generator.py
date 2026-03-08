from __future__ import annotations

import re


STOP_WORDS = {
    "the",
    "a",
    "an",
    "and",
    "or",
    "for",
    "to",
    "of",
    "in",
    "on",
    "with",
    "that",
    "this",
    "is",
    "are",
    "was",
    "were",
}


def _pick_keyword(sentence: str) -> str | None:
    words = re.findall(r"[A-Za-z][A-Za-z0-9-]+", sentence)
    keywords = [word for word in words if word.lower() not in STOP_WORDS and len(word) > 4]
    return max(keywords, key=len) if keywords else None


def _topic_from_sentence(sentence: str) -> str:
    words = re.findall(r"[A-Za-z][A-Za-z0-9-]+", sentence)
    topic_words = [word for word in words if word.lower() not in STOP_WORDS]
    return " ".join(topic_words[:2]) if topic_words else "general"


def generate_quiz(text: str, num_questions: int = 5) -> list[dict[str, str]]:
    sentences = re.split(r"(?<=[.!?])\s+", text)
    candidates = [sentence.strip() for sentence in sentences if len(sentence.strip()) > 40]
    questions: list[dict[str, str]] = []

    for sentence in candidates:
        keyword = _pick_keyword(sentence)
        if not keyword:
            continue
        question = sentence.replace(keyword, "_____ ", 1)
        question = f"Fill in the blank: {question}"
        questions.append(
            {
                "question": question,
                "answer": keyword,
                "topic": _topic_from_sentence(sentence),
            }
        )
        if len(questions) >= num_questions:
            break

    if not questions:
        questions.append(
            {
                "question": "What is one key concept from this document?",
                "answer": "Open-ended",
                "topic": "general",
            }
        )
    return questions
