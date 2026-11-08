
from app.clients.supabase_client import get_supabase_client


# REPOSITORY: Vytvorí nový rozhovor v databáze.
def create_conversation(title: str) -> dict:
    supabase = get_supabase_client()

    response = (
        supabase.table("conversations")
        .insert({"title": title})
        .execute()
    )

    return response.data[0]
