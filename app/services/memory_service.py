from app.repositories.memories import get_memories, save_memory, update_memory, delete_memory

# Rozhodne, či novú informáciu uložiť alebo aktualizovať.
def process_memory(key: str, value: str):
    memories = get_memories()
    for memory in memories:
        if memory["key"] == key:
            return update_memory(key, value)
    return save_memory(key, value)


# Skontroluje, či je informácia vhodná na uloženie.
def is_memory_allowed(key: str, value: str) -> bool:
    if key.strip() == "" or  value.strip() == "":
        return False
    else:
        return True


# Spracuje informácie, ktoré AI navrhla na zapamätanie.
def process_extracted_memories(memories: list[dict]):
    for memory in memories:
        key = memory["key"]
        value = memory["value"]
        if is_memory_allowed(key, value):
            process_memory(key, value)


