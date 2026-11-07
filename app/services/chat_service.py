from app.clients.ai_client import ask_ai

# SERVICE: Získa odpoveď od AI klienta a vráti ju routeru.
def generate_reply(message: str) -> str:
    reply = ask_ai(message)
    return reply
