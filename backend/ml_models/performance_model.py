from __future__ import annotations


def rank_focus_topics(
    topic_stats: dict[str, dict[str, float | int]],
    top_k: int = 3,
    min_attempts: int = 1,
) -> list[dict[str, float | int | str]]:
    topics: list[dict[str, float | int | str]] = []
    for topic, stats in topic_stats.items():
        attempts = int(stats.get("attempts", 0))
        accuracy = float(stats.get("accuracy", 0.0))
        if attempts < min_attempts:
            continue
        recommendation = (
            "High priority: review this topic and retry a quiz."
            if accuracy < 0.5
            else "Medium priority: practice 2-3 more questions."
            if accuracy < 0.75
            else "Strong topic: maintain with light review."
        )
        topics.append(
            {
                "topic": topic,
                "accuracy": round(accuracy, 2),
                "attempts": attempts,
                "recommendation": recommendation,
            }
        )

    ranked = sorted(topics, key=lambda item: (item["accuracy"], -int(item["attempts"])))
    return ranked[:top_k]
