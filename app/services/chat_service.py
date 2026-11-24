import logging
from app.clients.embedding_client import create_embedding
from app.repositories.embeddings import save_embedding
from app.clients.ai_client import ask_ai,extract_memories
from app.repositories.conversations import (
    save_message,
    get_messages,
    get_main_conversation,
    create_conversation,
)
from app.repositories.memories import get_memories
from app.repositories.embeddings import search_similar_messages
from app.services.memory_service import process_extracted_memories

logger = logging.getLogger(__name__)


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

    # Funkcia odošle text aktuálnej správy do OpenAI Embeddings API a vráti zoznam 1 536 desatinných čísel (list[float]).
    embedding = create_embedding(message)

    #Táto funkcia cez Supabase RPC zavolá našu SQL funkciu match_messages(), ktorá porovná vektory a vráti maximálne päť najpodobnejších správ.
    similar_messages = search_similar_messages(embedding, match_count=5)

    #Ukladáme správu používateľa do databázy.
    saved_message = save_message(conversation_id, role="user", content=message)

    history = get_messages(conversation_id)
    memories = get_memories()

    #Pripravuje množinu ID správ, podľa ktorej ich následne filtrujeme.
    history_ids = {item["id"] for item in history}
    filtered_messages = [item for item in similar_messages if item["message_id"] not in history_ids]


    rag_context = ""

    # Prechádzame staršie správy nájdené pomocou RAG a ich texty pridávame do jedného reťazca.
    for item in filtered_messages:
        rag_context += f"{item['content']}\n"

    memory_context = ""

    for memory in memories:
        memory_context += f"{memory['key']}: {memory['value']}\n"

    ai_history = [{"role": item["role"], "content": item["content"]}for item in history]

    # Do funkcie ask_ai() posielame dva rôzne typy informácií, ktoré ORION potrebuje na vytvorenie zmysluplnej odpovede.
    reply = ask_ai(ai_history,memory_context,rag_context)

    # Uloží odpoveď asistenta do tabuľky messages.
    save_message(conversation_id, role="assistant", content=reply)


    # INDEXOVANIE: Vytvorí a uloží embedding rozhovoru pre budúce RAG vyhľadávanie.
    try:
        conversation_chunk = build_conversation_chunk(message, reply)
        chunk_embedding = create_embedding(conversation_chunk)
        save_embedding(saved_message["id"], chunk_embedding, conversation_chunk)

    except Exception:
        logger.exception("Nepodarilo sa uložiť embedding rozhovoru")


    # PAMÄŤ: Extrahuje a uloží dôležité informácie do dlhodobej pamäte.
    try:
        memory_proposals = extract_memories(message)
        process_extracted_memories(memory_proposals)

    except Exception:
        logger.exception("Nepodarilo sa spracovať dlhodobú pamäť")

    return reply


# SERVICE: Spojí správu používateľa a odpoveď ORIONA do jedného textu
# na vytvorenie spoločného embeddingu pre RAG pamäť.
def build_conversation_chunk(user_message: str, ai_reply: str) -> str:
    return f"Používateľ: {user_message}\nORION: {ai_reply}"




# UNIT TEST: Overí, že zlyhanie ukladania embeddingu
# nezabráni ORIONOVI vrátiť vygenerovanú odpoveď.
def test_generate_reply_when_embedding_fails(
    mock_chat_dependencies,
    monkeypatch
):
    def fake_save_embedding(message_id, embedding, content):
        raise RuntimeError("Simulovaný výpadok Supabase")

    monkeypatch.setattr(
        "app.services.chat_service.save_embedding",
        fake_save_embedding
    )

    def fake_ask_ai(history, memory_context, rag_context):
        return "Ahoj, som ORION!"

    monkeypatch.setattr(
        "app.services.chat_service.ask_ai",
        fake_ask_ai
    )

    result = generate_reply("Ahoj ORION")

    assert result == "Ahoj, som ORION!"
