from pydantic import BaseModel,Field
from uuid import UUID

class ChatRequest(BaseModel):
    message: str
    conversation_id: UUID

class ConversationRequest(BaseModel):
    title: str = Field(min_length=1,max_length=100)


