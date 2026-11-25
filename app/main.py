from fastapi import FastAPI


from app.routers.chat import router as chat_router
from app.routers.conversation import router as conversation_router
from app.routers.memory import router as memory_router
from app.routers import voice
from pathlib import Path
from fastapi.staticfiles import StaticFiles


app = FastAPI()

app.include_router(chat_router)
app.include_router(conversation_router)
app.include_router(memory_router)
app.include_router(voice.router)


# ENDPOINT: Overí, či FastAPI backend ORIONA beží a odpovedá na požiadavky.
@app.get("/health")
def health_check():
    return {"status": "ok"}


# BACKEND: Sprístupní CSS a JavaScript hlasového rozhrania.
frontend_assets = Path(__file__).resolve().parent.parent / "frontend" / "assets"

app.mount(
    "/voice-assets",
    StaticFiles(directory=str(frontend_assets)),
    name="voice-assets"
)
