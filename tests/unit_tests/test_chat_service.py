
from app.services.chat_service import generate_reply
import pytest


# FIXTURE: Pripraví spoločné falošné závislosti pre testovanie
# chat_service bez skutočných volaní databázy a OpenAI.
@pytest.fixture
def mock_chat_dependencies(monkeypatch):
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

    def fake_get_messages(conversation_id):
        return [
            {
                "id": "message-1",
                "role": "user",
                "content": "Ahoj ORION"
            }
        ]

    def fake_get_memories():
        return [
            {"key": "programming_language", "value": "Python"}
        ]

    # Simuluje vytvorenie embeddingu bez volania OpenAI.
    def fake_create_embedding(text):
        return [0.1, 0.2, 0.3]

    # Simuluje uloženie spoločného embeddingu a textu rozhovoru bez volania Supabase.
    def fake_save_embedding(message_id, embedding, content):
        saved_embeddings.append({
            "message_id": message_id,
            "embedding": embedding,
            "content": content
        })

    def fake_search_similar_messages(embedding, match_count=5):
        return []



    # Simuluje extrakciu dlhodobej pamäte bez volania OpenAI.
    def fake_extract_memories(message):
        return []



    # Simuluje spracovanie pamäte bez zápisu do Supabase.
    def fake_process_extracted_memories(memories):
        return None



    monkeypatch.setattr(
        "app.services.chat_service.extract_memories",
        fake_extract_memories
    )

    monkeypatch.setattr(
        "app.services.chat_service.process_extracted_memories",
        fake_process_extracted_memories
    )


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
        "app.services.chat_service.create_embedding",
        fake_create_embedding
    )

    monkeypatch.setattr(
        "app.services.chat_service.save_embedding",
        fake_save_embedding
    )

    monkeypatch.setattr(
        "app.services.chat_service.search_similar_messages",
        fake_search_similar_messages
    )

    return {
        "saved_messages": saved_messages,
        "saved_embeddings": saved_embeddings
    }


# UNIT TEST: Overí generovanie odpovede, ukladanie správ a embeddingu
# pomocou falošných závislostí bez volania Supabase a OpenAI.
def test_generate_reply(mock_chat_dependencies, monkeypatch):

    saved_messages = mock_chat_dependencies["saved_messages"]
    saved_embeddings = mock_chat_dependencies["saved_embeddings"]

    def fake_ask_ai(history, memory_context,rag_context):
        return "Ahoj! Ako ti môžem pomôcť?"

    monkeypatch.setattr(
        "app.services.chat_service.ask_ai",
        fake_ask_ai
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
            "embedding": [0.1, 0.2, 0.3],
            "content": "Používateľ: Ahoj ORION\nORION: Ahoj! Ako ti môžem pomôcť?"
        }
    ]


# UNIT TEST: Overí, že sa relevantná staršia správa
# odovzdá AI ako RAG kontext.
def test_generate_reply_uses_rag_context(
    mock_chat_dependencies,
    monkeypatch
):
    captured_rag_context = []

    fake_rag_results = [
        {
            "message_id": "old-message-123",
            "content": "Pracovali sme na FastAPI testoch.",
            "similarity": 0.91
        }
    ]


    def fake_ask_ai(history, memory_context, rag_context):
        captured_rag_context.append(rag_context)
        return "Áno, pracovali sme na FastAPI testoch."

    def fake_search_similar_messages(embedding, match_count=5):
        return fake_rag_results

    monkeypatch.setattr(
        "app.services.chat_service.ask_ai",
        fake_ask_ai
    )

    monkeypatch.setattr(
        "app.services.chat_service.search_similar_messages",
        fake_search_similar_messages
    )

    result = generate_reply("Na čom sme pracovali?")

    assert result == "Áno, pracovali sme na FastAPI testoch."

    assert "Pracovali sme na FastAPI testoch." in captured_rag_context[0]





    # UNIT TEST: Overí, že zlyhanie ukladania embeddingu
    # nezabráni ORIONOVI vrátiť vygenerovanú odpoveď.
    def test_generate_reply_when_embedding_fails(
            mock_chat_dependencies,
            monkeypatch
    ):
        def fake_save_embedding(message_id, embedding, content):
            raise RuntimeError("Simulovaný výpadok Supabase")

        monkeypatch.setattr(
            "app.services.chat_service.save_embedding",
            fake_save_embedding
        )

        def fake_ask_ai(history, memory_context, rag_context):
            return "Ahoj, som ORION!"

        monkeypatch.setattr(
            "app.services.chat_service.ask_ai",
            fake_ask_ai
        )

        result = generate_reply("Ahoj ORION")

        assert result == "Ahoj, som ORION!"