from app.clients.embedding_client import create_embedding
from app.repositories.embeddings import save_embedding
from app.clients.ai_client import ask_ai
from app.repositories.conversations import (
    save_message,
    get_messages,
    get_conversation,
    get_main_conversation,
    create_conversation,
)
from app.repositories.memories import get_memories


# SERVICE: Nájde trvalú konverzáciu ORIONA alebo ju vytvorí, ak neexistuje.
def get_or_create_main_conversation() -> dict:
    conversation = get_main_conversation()
    if conversation:
        return conversation
    else:
        return create_conversation("orion_main")


# SERVICE: Uloží správu, načíta históriu a získa odpoveď AI.
def generate_reply(message: str) -> str:
    result = get_or_create_main_conversation()
    conversation_id = result["id"]

    saved_message = save_message(conversation_id, role="user", content=message)

    embedding = create_embedding(message)

    save_embedding(saved_message["id"], embedding)

    history = get_messages(conversation_id)
    memories = get_memories()

    memory_context = ""

    for memory in memories:
        memory_context += f"{memory['key']}: {memory['value']}\n"

    ai_history = [{"role": item["role"], "content": item["content"]}for item in history]

    reply = ask_ai(ai_history,memory_context)
    save_message(conversation_id, role="assistant", content=reply)

    return reply