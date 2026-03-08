from __future__ import annotations

import os
import re
from typing import Any


class StudySummarizer:
    def __init__(self) -> None:
        self._pipeline: Any = None
        self._use_transformers = os.getenv("USE_TRANSFORMERS", "false").lower() == "true"

    def _lazy_init_pipeline(self) -> None:
        if not self._use_transformers or self._pipeline is not None:
            return
        try:
            from transformers import pipeline

            self._pipeline = pipeline("summarization", model="sshleifer/distilbart-cnn-12-6")
        except Exception:
            self._pipeline = None

    def summarize(self, text: str, max_points: int = 5) -> list[str]:
        cleaned = re.sub(r"\s+", " ", text).strip()
        if not cleaned:
            return ["No readable content found in the document."]

        self._lazy_init_pipeline()
        if self._pipeline:
            try:
                result = self._pipeline(cleaned[:3500], max_length=140, min_length=50, do_sample=False)
                summary_text = result[0]["summary_text"]
                return self._to_bullets(summary_text, max_points=max_points)
            except Exception:
                pass

        return self._heuristic_summary(cleaned, max_points=max_points)

    def _to_bullets(self, text: str, max_points: int) -> list[str]:
        sentences = re.split(r"(?<=[.!?])\s+", text)
        bullets = [sentence.strip() for sentence in sentences if len(sentence.strip()) > 25]
        return bullets[:max_points] if bullets else [text[:240]]

    def _heuristic_summary(self, text: str, max_points: int) -> list[str]:
        sentences = re.split(r"(?<=[.!?])\s+", text)
        candidates = [sentence.strip() for sentence in sentences if len(sentence.strip()) > 35]
        if not candidates:
            return [text[:220]]

        ranked = sorted(candidates, key=len, reverse=True)
        picks = ranked[:max_points]
        return sorted(picks, key=lambda sentence: text.find(sentence))


summarizer = StudySummarizer()
