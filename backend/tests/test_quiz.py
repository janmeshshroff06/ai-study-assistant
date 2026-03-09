from fastapi.testclient import TestClient

from backend.app import app


client = TestClient(app)


def test_quiz_generation_returns_5_tagged_questions_and_is_tied_to_doc() -> None:
    text = (
        "Binary search works by repeatedly dividing a sorted array until the target is found efficiently. "
        "The midpoint comparison determines whether the algorithm continues on the left side or right side. "
        "Time complexity for binary search is logarithmic, which is significantly faster than linear scans. "
        "Implementations usually maintain low and high pointers and update bounds after each comparison. "
        "Developers should test edge cases to avoid off-by-one bugs in loop conditions and index updates. "
        "Correct boundary handling is required to guarantee termination when the target does not exist."
    )
    upload_response = client.post(
        "/api/upload",
        data={"user_id": "quiz-user"},
        files={"file": ("binary_search.txt", text.encode("utf-8"), "text/plain")},
    )
    assert upload_response.status_code == 200
    doc_id = upload_response.json()["doc_id"]

    first_quiz_response = client.post(f"/api/quiz/{doc_id}")
    assert first_quiz_response.status_code == 200
    first_body = first_quiz_response.json()
    assert first_body["doc_id"] == doc_id
    assert len(first_body["questions"]) == 5

    for question in first_body["questions"]:
        assert question["question"].startswith("Fill in the blank:")
        assert question["answer"].strip()
        assert question["topic"].strip()

    second_quiz_response = client.post(f"/api/quiz/{doc_id}")
    assert second_quiz_response.status_code == 200
    assert second_quiz_response.json()["questions"] == first_body["questions"]


def test_quiz_missing_document_returns_404() -> None:
    response = client.post("/api/quiz/not-a-real-id")
    assert response.status_code == 404
    assert response.json()["detail"] == "Document not found."
