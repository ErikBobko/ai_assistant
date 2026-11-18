from pydantic import BaseModel,Field
from uuid import UUID

#Keď používateľ pošle AI správu
class ChatRequest(BaseModel):
    message: str
    conversation_id: UUID

#Keď vytvárame novú konverzáciu
class ConversationRequest(BaseModel):
    title: str = Field(min_length=1,max_length=100)


