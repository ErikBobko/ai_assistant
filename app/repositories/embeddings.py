
from app.clients.supabase_client import get_supabase_client


# REPOSITORY: Uloží embedding konkrétnej správy do databázy.
def save_embedding(message_id: str, embedding: list[float],content:str) -> dict:
    supabase_client = get_supabase_client()

    response = (
        supabase_client.table("message_embeddings")
        .insert({"message_id": message_id, "embedding": embedding,"content":content})
        .execute()
    )

    return response.data[0]


# REPOSITORY: Vyhľadá významovo podobné správy pomocou Supabase RPC.
def search_similar_messages(
    query_embedding: list[float],
    match_count: int = 5
) -> list[dict]:
    supabase_client = get_supabase_client()
    response = (
        supabase_client.rpc(
            "match_messages",
            {
                "query_embedding": query_embedding,
                "match_count": match_count
            }
        )
        .execute()
    )
    return response.data