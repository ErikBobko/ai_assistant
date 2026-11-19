
from app.clients.supabase_client import get_supabase_client


# REPOSITORY: Uloží embedding konkrétnej správy do databázy.
def save_embedding(message_id: str, embedding: list[float]) -> dict:
    supabase_client = get_supabase_client()

    response = (
        supabase_client.table("message_embeddings")
        .insert({"message_id": message_id, "embedding": embedding})
        .execute()
    )

    return response.data[0]