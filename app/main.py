from fastapi import FastAPI


from app.routers.chat import router as chat_router
from app.routers.conversation import router as conversation_router
from app.routers.memory import router as memory_router

app = FastAPI()

app.include_router(chat_router)
app.include_router(conversation_router)
app.include_router(memory_router)


# ENDPOINT: Overí, či FastAPI backend ORIONA beží a odpovedá na požiadavky.
@app.get("/health")
def health_check():
    return {"status": "ok"}
