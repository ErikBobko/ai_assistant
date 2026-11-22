from app.services.chat_service import generate_reply



# UNIT TEST: Overí spracovanie správy bez volania databázy a OpenAI.
def test_generate_reply(monkeypatch):
    saved_messages = []
    saved_embeddings = []

    def fake_get_or_create_main_conversation():
        return {
            "id": "test-uuid",
            "title": "orion_main"
        }

    def fake_save_message(conversation_id, role, content):
        saved_message = {
            "id": f"message-{len(saved_messages) + 1}",
            "conversation_id": conversation_id,
            "role": role,
            "content": content
        }

        saved_messages.append(saved_message)
        return saved_message

    # Simuluje vytvorenie embeddingu bez volania OpenAI.
    def fake_create_embedding(text):
        return [0.1, 0.2, 0.3]


    # Simuluje uloženie embeddingu bez volania Supabase.
    def fake_save_embedding(message_id, embedding):
        saved_embeddings.append({
            "message_id": message_id,
            "embedding": embedding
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


    monkeypatch.setattr(
        "app.services.chat_service.create_embedding",
        fake_create_embedding
    )

    monkeypatch.setattr(
        "app.services.chat_service.save_embedding",
        fake_save_embedding
    )

    result = generate_reply("Ahoj ORION")

    assert result == "Ahoj! Ako ti môžem pomôcť?"
    assert len(saved_messages) == 2

    assert saved_messages[0] == {
        "id": "message-1",
        "conversation_id": "test-uuid",
        "role": "user",
        "content": "Ahoj ORION"
    }

    assert saved_messages[1] == {
        "id": "message-2",
        "conversation_id": "test-uuid",
        "role": "assistant",
        "content": "Ahoj! Ako ti môžem pomôcť?"
    }

    assert saved_embeddings == [
        {
            "message_id": "message-1",
            "embedding": [0.1, 0.2, 0.3]
        }
    ]
