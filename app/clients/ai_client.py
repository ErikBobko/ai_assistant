
from openai import OpenAI
from dotenv import load_dotenv


load_dotenv()

client = OpenAI()

# CLIENT: Odošle správu do OpenAI API a vráti text odpovede.
def ask_ai(history: list) -> str:
    response = client.responses.create(
        model="gpt-4.1-mini",
        input=history,
    )

    return response.output_text