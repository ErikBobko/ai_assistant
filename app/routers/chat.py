from fastapi import APIRouter
from app.models.chat import ChatRequest
from app.services.chat_service import generate_reply

router = APIRouter(
    prefix="/chat",
)

# ROUTER: Prijme správu používateľa, zavolá službu na vygenerovanie odpovede
# a vráti odpoveď AI spolu s ID konverzácie.

@router.post("/")
def chat(request: ChatRequest):
    reply = generate_reply(request.message,str(request.conversation_id))
    return {"reply": reply,"conversation_id": request.conversation_id}