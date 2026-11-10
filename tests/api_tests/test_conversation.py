from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)

# API TEST: Overí úspešné vytvorenie konverzácie bez volania Supabase.
def test_create_conversation_success(monkeypatch):
    def fake_create_conversation_success(title:str):
        return {
            "id": "abc-123",
            "title": title,
            "created_at": "2026-11-10T16:00:00"
        }
    monkeypatch.setattr("app.routers.conversation.create_conversation", fake_create_conversation_success)

    response = client.post(
        "/conversations/",
        json={"title": "Učenie FastAPI"}
    )

    assert response.status_code == 200
    assert response.json() == {"id": "abc-123",
            "title": "Učenie FastAPI",
            "created_at": "2026-11-10T16:00:00"}


# API TEST: Overí odmietnutie požiadavky bez povinného názvu konverzácie.
def test_create_conversation_missing_title():
    response = client.post(
        "/conversations/",
        json={}
    )
    assert response.status_code == 422


# API TEST: Overí odmietnutie prázdneho názvu konverzácie.
def test_create_conversation_empty_title():
    response = client.post(
        "/conversations/",
        json={"title":""}
    )
    assert response.status_code == 422