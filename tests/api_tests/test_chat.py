
from fastapi.testclient import TestClient
from app.main import app
from app.services.chat_service import get_or_create_main_conversation
client = TestClient(app)



# API TEST: Overí úspešnú odpoveď endpointu POST /chat/.
def test_chat_success(monkeypatch):
    def fake_generate_reply(message: str) -> str:
        return "Ahoj"

    monkeypatch.setattr(
        "app.routers.chat.generate_reply",
        fake_generate_reply
    )

    response = client.post(
        "/chat/",
        json={"message": "Ahoj"}
    )

    assert response.status_code == 200
    assert response.json() == {"reply": "Ahoj"}


# API TEST: Overí HTTP 422, ak v požiadavke chýba povinné pole message.
def test_chat_missing_message():
    response = client.post(
        "/chat/",
        json={}
    )

    assert response.status_code == 422



# API TEST: Overí HTTP 422, ak správa obsahuje iba medzery.
def test_chat_whitespace_message():
    response = client.post(
        "/chat/",
        json={"message": "   "}
    )

    assert response.status_code == 422


# UNIT TEST: Overí vytvorenie hlavnej konverzácie, ak ešte neexistuje.
def test_create_main_conversation_when_missing(monkeypatch):
    def fake_get_main_conversation():
        return None

    def fake_create_conversation(title):
        return {"id": "test-uuid", "title": title}

    monkeypatch.setattr(
        "app.services.chat_service.get_main_conversation",
        fake_get_main_conversation
    )

    monkeypatch.setattr(
        "app.services.chat_service.create_conversation",
        fake_create_conversation
    )

    result = get_or_create_main_conversation()

    assert result["title"] == "orion_main"
    assert result["id"] == "test-uuid"

