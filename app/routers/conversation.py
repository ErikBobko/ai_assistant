from fastapi import APIRouter

from app.repositories.conversations import create_conversation
from app.models.chat import ConversationRequest

router = APIRouter(prefix="/conversations", tags=["conversation"])

# ROUTER: Prijme názov novej konverzácie, vytvorí ju v databáze
# a vráti údaje vytvorenej konverzácie.

@router.post("/")
def conversation(request:ConversationRequest)-> dict:
    conversation = create_conversation(request.title)
    return conversation
