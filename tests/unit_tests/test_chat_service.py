from app.services.chat_service import generate_reply



# UNIT TEST: Overí spracovanie správy bez volania databázy a OpenAI.
def test_generate_reply(monkeypatch):
    saved_messages = []

    def fake_get_or_create_main_conversation():
        return {
            "id": "test-uuid",
            "title": "orion_main"
        }

    def fake_save_message(conversation_id, role, content):
        saved_messages.append({
            "conversation_id": conversation_id,
            "role": role,
            "content": content
        })

    def fake_get_messages(conversation_id):
        return [
            {"role": "user", "content": "Ahoj ORION"}
        ]

    def fake_get_memories():
        return [
            {"key": "programming_language", "value": "Python"}
        ]

    def fake_ask_ai(history, memory_context):
        return "Ahoj! Ako ti môžem pomôcť?"

    monkeypatch.setattr(
        "app.services.chat_service.get_or_create_main_conversation",
        fake_get_or_create_main_conversation
    )

    monkeypatch.setattr(
        "app.services.chat_service.save_message",
        fake_save_message
    )

    monkeypatch.setattr(
        "app.services.chat_service.get_messages",
        fake_get_messages
    )

    monkeypatch.setattr(
        "app.services.chat_service.get_memories",
        fake_get_memories
    )

    monkeypatch.setattr(
        "app.services.chat_service.ask_ai",
        fake_ask_ai
    )

    result = generate_reply("Ahoj ORION")

    assert result == "Ahoj! Ako ti môžem pomôcť?"
    assert len(saved_messages) == 2

    assert saved_messages[0] == {
        "conversation_id": "test-uuid",
        "role": "user",
        "content": "Ahoj ORION"
    }

    assert saved_messages[1] == {
        "conversation_id": "test-uuid",
        "role": "assistant",
        "content": "Ahoj! Ako ti môžem pomôcť?"
    }



    def fake_get_messages(conversation_id):
        return [
            {"role": "user", "content": "Ahoj"}
        ]

    monkeypatch.setattr("app.services.chat_service.get_messages",
                        fake_get_messages)

    def fake_ask_ai(history):
        return "Ahoj, ako ti môžem pomôcť?"

    monkeypatch.setattr("app.services.chat_service.ask_ai",
                        fake_ask_ai)

    # Simuluje existujúcu konverzáciu bez volania Supabase.
    def fake_get_conversation(conversation_id):
        return {"id": conversation_id, "title": "Test conversation"}

    monkeypatch.setattr(
        "app.services.chat_service.get_conversation",
        fake_get_conversation
    )

    result = generate_reply(message = "Ahoj", conversation_id = "d5990fd3-edef-451d-ab79-bb3635c20b47")

    assert result == "Ahoj, ako ti môžem pomôcť?"
    assert len(saved_messages) == 2
    assert saved_messages[0]["conversation_id"] == "d5990fd3-edef-451d-ab79-bb3635c20b47"
    assert saved_messages[0]["role"] == "user"
    assert saved_messages[1]["role"] == "assistant"
    assert saved_messages[1]["content"] == "Ahoj, ako ti môžem pomôcť?"
    assert saved_messages[0]["content"] == "Ahoj"