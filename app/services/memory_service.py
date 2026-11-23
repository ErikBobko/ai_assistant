from app.repositories.memories import get_memories, save_memory, update_memory
from pydantic import ValidationError
from app.models.memory import MemoryProposal


ALLOWED_MEMORY_KEYS = {
    "career_goal",
    "programming_language",
    "preferred_language",
    "response_style",
    "learning_goal"
}

# Rozhodne, či novú informáciu uložiť alebo aktualizovať.
def process_memory(key: str, value: str):
    memories = get_memories()
    for memory in memories:
        if memory["key"] == key:
            return update_memory(key, value)
    return save_memory(key, value)


# Skontroluje, či je informácia vhodná na uloženie.
def is_memory_allowed(key: str, value: str) -> bool:
    if key not in ALLOWED_MEMORY_KEYS:
        return False

    try:
        MemoryProposal(key=key, value=value)
        return True
    except ValidationError:
        return False

# Spracuje informácie, ktoré AI navrhla na zapamätanie.
def process_extracted_memories(memories: list[dict]):
    for memory in memories:
        key = memory.get("key")
        value = memory.get("value")

        if not isinstance(key, str) or not isinstance(value, str):
            continue

        if is_memory_allowed(key, value):
            process_memory(key, value)

