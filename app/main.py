from fastapi import FastAPI
from app.routers.chat import router as chat_router

app = FastAPI()

app.include_router(chat_router)


@app.get("/health")
def health_check():
    return {"status": "ok"}
