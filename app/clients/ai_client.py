from openai import Client
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI()

# CLIENT: Odošle správu do OpenAI API a vráti text odpovede.
def ask_ai(message: str) -> str:
    response = client.responses.create(
        model="gpt-4.1-mini",
        input=message
    )

    return response.output_text