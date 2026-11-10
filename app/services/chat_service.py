from fastapi import HTTPException
from app.clients.ai_client import ask_ai
from app.repositories.conversations import save_message, get_messages,get_conversation


# SERVICE: Uloží správu, načíta históriu a získa odpoveď AI.
def generate_reply(message: str, conversation_id: str) -> str:

    conversation = get_conversation(conversation_id)
    if conversation is None:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    save_message(conversation_id, role="user", content=message)

    history = get_messages(conversation_id)

    ai_history = [{"role": item["role"], "content": item["content"]}for item in history]
    reply = ask_ai(ai_history)
    save_message(conversation_id, role="assistant", content=reply)

    return reply