
from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)



# API TEST: Overí úspešnú odpoveď endpointu POST /chat/.
def test_chat_success(monkeypatch):
    def fake_generate_reply(message: str) -> str:
        return message

    monkeypatch.setattr("app.routers.chat.generate_reply", fake_generate_reply)

    response = client.post(
        "/chat/",
        json={"message": "Ahoj"}
    )


    assert response.status_code == 200
    assert response.json() == {"reply": "Ahoj"}

