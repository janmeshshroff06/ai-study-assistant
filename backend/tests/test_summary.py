from fastapi.testclient import TestClient

from backend.app import app


client = TestClient(app)


def test_summary_generation_returns_3_to_5_bullets_for_long_text() -> None:
    text = (
        "Binary search works by repeatedly dividing a sorted array in half until the target value is found. "
        "The algorithm compares the target with the middle element and eliminates one half of the array each step. "
        "This divide-and-conquer strategy reduces time complexity and makes large searches efficient in practice. "
        "Students should remember that binary search requires sorted data and random access for consistent performance. "
        "Off-by-one mistakes often happen when updating low and high pointers after a comparison decision. "
        "A careful loop condition helps avoid infinite loops and ensures the search terminates correctly."
    )

    upload_response = client.post(
        "/api/upload",
        data={"user_id": "summary-user"},
        files={"file": ("binary_search.txt", text.encode("utf-8"), "text/plain")},
    )
    assert upload_response.status_code == 200
    doc_id = upload_response.json()["doc_id"]

    summary_response = client.get(f"/api/summary/{doc_id}")
    assert summary_response.status_code == 200

    body = summary_response.json()
    assert body["doc_id"] == doc_id
    assert 3 <= len(body["bullets"]) <= 5
    assert all(isinstance(bullet, str) and bullet.strip() for bullet in body["bullets"])


def test_summary_missing_document_returns_404() -> None:
    response = client.get("/api/summary/not-a-real-id")
    assert response.status_code == 404
    assert response.json()["detail"] == "Document not found."
