
from datetime import datetime
from zoneinfo import ZoneInfo

from app.core.prompts import SYSTEM_PROMPT


# Vytvorí informáciu o aktuálnom dátume a čase na Slovensku.
def get_time_context() -> str:
    now = datetime.now(ZoneInfo("Europe/Bratislava"))

    return (
        f"Aktuálny dátum a čas na Slovensku: "
        f"{now.strftime('%d.%m.%Y %H:%M:%S')}. "
        "Ak sa používateľ opýta na dátum alebo čas, "
        "použi túto informáciu."
    )


# Pripraví konfiguráciu novej hlasovej relácie OpenAI Realtime.
def build_voice_session_config() -> dict:
    return {
        "session": {
            "type": "realtime",
            "model": "gpt-realtime-2.1",
            "instructions": SYSTEM_PROMPT + "\n\n" + get_time_context(),

            "tools": [
                {
                    "type": "function",
                    "name": "search_memory",
                    "description": (
                        "Vyhľadáva informácie zo starších rozhovorov používateľa. "
                        "Použi ho vždy, keď sa používateľ pýta na minulé rozhovory "
                        "alebo informácie, ktoré ti predtým povedal. "
                        "Do parametra query vlož úplnú prirodzenú otázku používateľa "
                        "so zachovaním všetkých dôležitých súvislostí. "
                        "Nepoužívaj iba zoznam kľúčových slov."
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
