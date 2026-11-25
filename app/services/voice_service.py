from app.clients.embedding_client import create_embedding
from app.repositories.embeddings import search_similar_messages


# SERVICE: Vyhľadá staršie rozhovory podobné hlasovej otázke.
def search_voice_context(query: str) -> str:
    embedding = create_embedding(query)

    similar_messages = search_similar_messages(
        embedding,
        match_count=5
    )

    return "\n".join(
        item["content"] for item in similar_messages
    )