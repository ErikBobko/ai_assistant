
from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)



# API TEST: Overí úspešnú odpoveď endpointu POST /chat/.
def test_chat_success(monkeypatch):
    def fake_generate_reply(message: str,conversation_id:str) -> str:
        return "Ahoj"

    monkeypatch.setattr("app.routers.chat.generate_reply", fake_generate_reply)

    response = client.post(
        "/chat/",
        json={"message": "Ahoj","conversation_id": "d5990fd3-edef-451d-ab79-bb3635c20b47"},
    )


    assert response.status_code == 200
    assert response.json() == {"reply": "Ahoj", "conversation_id": "d5990fd3-edef-451d-ab79-bb3635c20b47"}


# API TEST: Overí chýbajúci povinný identifikátor konverzácie.
def test_chat_missing_conversation_id():
    response = client.post(
        "/chat/",
        json={"message": "Ahoj"}
    )

    assert response.status_code == 422

# API TEST: Overí odmietnutie neplatného UUID konverzácie.
def test_chat_invalid_uuid():
    response = client.post(
        "/chat/",
        json={"message": "Ahoj","conversation_id": "22UUI"}

    )

    assert response.status_code == 422

