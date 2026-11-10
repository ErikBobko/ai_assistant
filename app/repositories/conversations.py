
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


# REPOSITORY: Uloží správu používateľa alebo AI asistenta do tabuľky messages.
def save_message(conversation_id:str,role:str,content:str) -> dict:
    supabase = get_supabase_client()

    response = (
        supabase.table("messages")
        .insert({"conversation_id": conversation_id, "role": role, "content": content})
        .execute()
    )

    return response.data[0]



# REPOSITORY: Načíta všetky správy konkrétneho rozhovoru z databázy v chronologickom poradí.
def get_messages(conversation_id:str) -> list:
    supabase = get_supabase_client()

    response = (
        supabase.table("messages")
        .select("*")
        .eq("conversation_id", conversation_id)
        .order("created_at")
        .execute()

    )
    return response.data


# REPOSITORY: Overí, či konverzácia existuje v databáze.
def get_conversation(conversation_id: str):
    supabase = get_supabase_client()

    response = (
        supabase.table("conversations")
        .select("*")
        .eq("id", conversation_id)
        .execute()
    )

    if response.data:
        return response.data[0]

    return None

