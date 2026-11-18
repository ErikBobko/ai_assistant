from pydantic import BaseModel,Field,ConfigDict


# MODEL: Validuje správu používateľa odoslanú ORIONOVI.
class ChatRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    message: str = Field(min_length=1,max_length=2000)


#Keď vytvárame novú konverzáciu
class ConversationRequest(BaseModel):
    title: str = Field(min_length=1,max_length=100)


