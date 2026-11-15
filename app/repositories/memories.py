from urllib import response

from app.clients.supabase_client import get_supabase_client

from datetime import datetime, timezone

supabase = get_supabase_client()


# Načíta všetky uložené informácie z dlhodobej pamäte.
def get_memories():
    response = supabase.table("memories").select("*").execute()
    return response.data

# Uloží novú informáciu do dlhodobej pamäte ORIONA.
def save_memory(key: str, value: str):
    response = supabase.table("memories").insert({"key": key, "value": value}).execute()
    return response.data

# Aktualizuje existujúcu informáciu v dlhodobej pamäti.
def update_memory(key: str, value: str):
    response = supabase.table("memories").update({"value": value,"updated_at": datetime.now(timezone.utc).isoformat()}).eq("key", key).execute()
    return response.data

# Odstráni informáciu z dlhodobej pamäte podľa jej kľúča.
def delete_memory(key: str):
    response = supabase.table("memories").delete().eq("key", key).execute()
    return response.data



