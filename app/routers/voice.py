import os
import requests

from fastapi import APIRouter, HTTPException
from dotenv import load_dotenv
from pathlib import Path
from fastapi.responses import FileResponse
from app.repositories.memories import get_memories
from app.core.prompts import SYSTEM_PROMPT
from app.models.voice import VoiceSearchRequest
from app.services.voice_service import search_voice_context

load_dotenv()

router = APIRouter(prefix="/voice", tags=["Voice"])


# ENDPOINT: Vyhľadá relevantné staršie rozhovory.
@router.post("/search")
def search_voice_memory(request: VoiceSearchRequest):
    context = search_voice_context(request.query)

    return {"context": context}


# SERVICE: Pripraví uložené informácie používateľa pre hlasového ORIONA.
def get_voice_memory_context() -> str:
    memories = get_memories()

    memory_context = ""

    for memory in memories:
        memory_context += f"{memory['key']}: {memory['value']}\n"


    return memory_context


# ENDPOINT: Vytvorí dočasný token pre hlasové spojenie s OpenAI.
@router.post("/session")
def create_voice_session():
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="OpenAI API key is not configured"
        )

    session_config = {
        "session": {
            "type": "realtime",
            "model": "gpt-realtime-2.1",
            "instructions": SYSTEM_PROMPT,
            # Nástroj umožní hlasovému ORIONOVI vyhľadávať v starších rozhovoroch.
            "tools": [
                {
                    "type": "function",
                    "name": "search_memory",
                    "description": (
                        "Vyhľadá relevantné informácie zo starších "
                        "rozhovorov používateľa."
                    ),
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "Otázka alebo téma na vyhľadanie."
                            }
                        },
                        "required": ["query"]
                    }
                }
            ],
            "tool_choice": "auto",
            "audio": {
                "output": {
                    "voice": "marin"
                }
            }
        }
    }



    try:
        response = requests.post(
            "https://api.openai.com/v1/realtime/client_secrets",
            headers={
                "Authorization": f"Bearer {api_key}"
            },
            json=session_config,
            timeout=15
        )

        response.raise_for_status()

        # ENDPOINT: Pridá uloženú pamäť k údajom hlasovej relácie.
        session_data = response.json()
        session_data["memory_context"] = get_voice_memory_context()

        return session_data

    except (requests.RequestException, ValueError):
        raise HTTPException(
            status_code=502,
            detail="Could not create voice session"
        )


# ENDPOINT: Zobrazí HTML stránku hlasového asistenta.
@router.get("/ui", include_in_schema=False)
def get_voice_ui():
    project_root = Path(__file__).resolve().parents[2]

    html_path = (
        project_root
        / "frontend"
        / "assets"
        / "voice.html"
    )

    return FileResponse(html_path, media_type="text/html")