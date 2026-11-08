
import os

from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv()

# CLIENT: Vytvorí spojenie medzi naším backendom a Supabase.
def get_supabase_client() -> Client:
    url = os.environ["SUPABASE_URL"]
    key = os.environ["SUPABASE_KEY"]

    return create_client(url, key)
