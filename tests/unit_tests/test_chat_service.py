

from app.services.chat_service import generate_reply


def test_generate_reply():
    message = "Ahoj"
    response = generate_reply(message)

    assert response == "Napísal si: Ahoj"

