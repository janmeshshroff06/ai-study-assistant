from fastapi.testclient import TestClient

from backend.app import app


client = TestClient(app)


def test_upload_text_and_fetch_document() -> None:
    payload = {
        "file": ("lecture.txt", b"Binary search works on sorted arrays.", "text/plain")
    }
    response = client.post("/api/upload", data={"user_id": "u1"}, files=payload)

    assert response.status_code == 200
    body = response.json()
    assert body["file_name"] == "lecture.txt"
    assert body["char_count"] > 0
    assert body["doc_id"]

    fetch_response = client.get(f"/api/documents/{body['doc_id']}")
    assert fetch_response.status_code == 200
    doc = fetch_response.json()
    assert doc["user_id"] == "u1"
    assert "Binary search" in doc["preview"]


def test_upload_empty_text_returns_400() -> None:
    payload = {"file": ("empty.txt", b"   ", "text/plain")}
    response = client.post("/api/upload", data={"user_id": "u1"}, files=payload)

    assert response.status_code == 400
    assert response.json()["detail"] == "Could not extract readable text from file."


def test_missing_document_returns_404() -> None:
    response = client.get("/api/documents/not-a-real-id")

    assert response.status_code == 404
    assert response.json()["detail"] == "Document not found."
