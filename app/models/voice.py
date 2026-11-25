from pydantic import BaseModel, Field


# MODEL: Validuje otázku pre vyhľadávanie v RAG pamäti.
class VoiceSearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=1000)