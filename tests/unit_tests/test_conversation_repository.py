
from unittest.mock import MagicMock
from app.repositories.conversations import create_conversation, save_message,get_messages



# UNIT TEST: Overí vytvorenie rozhovoru bez volania skutočnej databázy.
def test_create_conversation(monkeypatch):

    fake_conversation = {
        "id": "abc-123",
        "title": "Python test"
    }

    fake_client = MagicMock()

    fake_client.table.return_value.insert.return_value.execute.return_value.data = [
        fake_conversation
    ]

    def fake_get_supabase_client():
        return fake_client

    monkeypatch.setattr(
        "app.repositories.conversations.get_supabase_client",
        fake_get_supabase_client
    )

    result = create_conversation("Python test")

    assert result == fake_conversation
    fake_client.table.assert_called_once_with("conversations")
    fake_client.table.return_value.insert.assert_called_once_with({"title": "Python test"})




# UNIT TEST: Overí uloženie správy do databázy pomocou falošného Supabase klienta.
def test_save_message(monkeypatch):
    fake_message = {
        "id": "abc-123",
        "conversation_id": "abc-123",
        "role": "user",
        "content": "test message"
    }
    fake_client = MagicMock()

    fake_client.table.return_value.insert.return_value.execute.return_value.data = [
        fake_message
    ]

    def fake_get_supabase_client():
        return fake_client
    monkeypatch.setattr(
        "app.repositories.conversations.get_supabase_client",
        fake_get_supabase_client
    )

    result = save_message(conversation_id="abc-123",role="user",content="test message")

    assert result == fake_message
    fake_client.table.return_value.insert.assert_called_once_with({"conversation_id": "abc-123", "role": "user", "content": "test message"})
    fake_client.table.assert_called_once_with("messages")





    # UNIT TEST: Overí načítanie správ konkrétneho rozhovoru
    # a správne filtrovanie a zoradenie bez volania skutočnej databázy.
def test_get_messages(monkeypatch):
    fake_messages = [
        {
            "conversation_id": "abc-123",
            "role": "assistant",
            "content": "Ahoj, ako ti môžem pomôcť?"
        },
        {
            "conversation_id": "abc-123",
            "role": "user",
            "content": "Ahoj"
        }
    ]
    fake_client = MagicMock()

    fake_client.table.return_value.select.return_value.eq.return_value.order.return_value.limit.return_value.execute.return_value.data = fake_messages

    def fake_get_supabase_client():
        return fake_client

    monkeypatch.setattr(
        "app.repositories.conversations.get_supabase_client",
        fake_get_supabase_client
    )

    result = get_messages(conversation_id="abc-123")

    assert result == fake_messages[::-1]
    fake_client.table.assert_called_once_with("messages")
    fake_client.table.return_value.select.assert_called_once_with("*")
    fake_client.table.return_value.select.return_value.eq.assert_called_once_with(
        "conversation_id", "abc-123"
    )
    fake_client.table.return_value.select.return_value.eq.return_value.order.assert_called_once_with(
        "created_at", desc=True
    )
    fake_client.table.return_value.select.return_value.eq.return_value.order.return_value.limit.assert_called_once_with(
        20
    )







