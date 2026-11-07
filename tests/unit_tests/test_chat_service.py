

from app.services.chat_service import generate_reply

# UNIT TEST: Overí návratovú hodnotu service bez volania OpenAI API.
def test_generate_reply(monkeypatch):
    def fake_ask_ai(message: str) -> str:
        return message


    monkeypatch.setattr("app.services.chat_service.ask_ai", fake_ask_ai)

    response = generate_reply("Ahoj")

    assert response == "Ahoj"
