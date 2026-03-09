from fastapi.testclient import TestClient

from backend.app import app


client = TestClient(app)


def test_submit_quiz_tracks_topic_accuracy_and_recommendations() -> None:
    text = (
        "Recursion is a function calling itself with smaller inputs until a base case is reached. "
        "Arrays store elements in contiguous memory locations and support index-based access. "
        "Graph traversal algorithms explore nodes and edges to discover connectivity patterns. "
        "Hash maps provide average constant-time lookups for key-value pairs. "
        "Sorting algorithms arrange elements into a defined ordering for efficient search."
    )
    upload_response = client.post(
        "/api/upload",
        data={"user_id": "perf-user"},
        files={"file": ("topics.txt", text.encode("utf-8"), "text/plain")},
    )
    assert upload_response.status_code == 200
    doc_id = upload_response.json()["doc_id"]

    quiz_response = client.post(f"/api/quiz/{doc_id}")
    assert quiz_response.status_code == 200

    submit_response = client.post(
        "/api/quiz/submit",
        json={
            "user_id": "perf-user",
            "doc_id": doc_id,
            "responses": [
                {"question": "q1", "topic": "recursion", "is_correct": False},
                {"question": "q2", "topic": "recursion", "is_correct": False},
                {"question": "q3", "topic": "arrays", "is_correct": True},
                {"question": "q4", "topic": "arrays", "is_correct": True},
                {"question": "q5", "topic": "graphs", "is_correct": False},
            ],
        },
    )
    assert submit_response.status_code == 200
    submission = submit_response.json()
    assert submission["score"] == 2
    assert submission["total"] == 5
    assert submission["accuracy"] == 0.4

    recommendation_response = client.get("/api/recommendations/perf-user")
    assert recommendation_response.status_code == 200
    body = recommendation_response.json()
    assert body["user_id"] == "perf-user"
    assert len(body["focus_topics"]) >= 3
    assert body["focus_topics"][0]["topic"] == "recursion"
    assert body["focus_topics"][0]["accuracy"] == 0.0
    assert body["focus_topics"][0]["attempts"] == 2
    assert body["focus_topics"][0]["recommendation"].startswith("High priority")


def test_submit_quiz_missing_document_returns_404() -> None:
    response = client.post(
        "/api/quiz/submit",
        json={
            "user_id": "perf-user",
            "doc_id": "not-a-real-id",
            "responses": [{"question": "q1", "topic": "recursion", "is_correct": True}],
        },
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "Document not found."


def test_recommendations_for_unknown_user_are_empty() -> None:
    response = client.get("/api/recommendations/no-history-user")
    assert response.status_code == 200
    assert response.json()["focus_topics"] == []
