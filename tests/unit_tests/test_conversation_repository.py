
from unittest.mock import MagicMock
from app.repositories.conversations import create_conversation


# UNIT TEST: Overí vytvorenie rozhovoru bez volania skutočnej databázy.
def test_create_conversation(monkeypatch):

    fake_conversation = {
        "id": "abc-123",
        "title": "Python test"
    }

    fake_client = MagicMock()

    # Simulujem odpoveď databázy po vykonaní INSERT
    fake_client.table.return_value.insert.return_value.execute.return_value.data = [
        fake_conversation
    ]

    # Funkcia, ktorá vráti falošného klienta
    def fake_get_supabase_client():
        return fake_client

    # Nahradím skutočnú funkciu na získanie Supabase klienta
    monkeypatch.setattr(
        "app.repositories.conversations.get_supabase_client",
        fake_get_supabase_client
    )

    # Zavolám testovanú repository funkciu
    result = create_conversation("Python test")

    assert result == fake_conversation
    fake_client.table.assert_called_once_with("conversations")
    fake_client.table.return_value.insert.assert_called_once_with({"title": "Python test"})







