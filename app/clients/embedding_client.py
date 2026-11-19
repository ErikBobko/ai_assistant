from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


client = OpenAI()

# CLIENT: Prevedie text na embedding pomocou OpenAI API.
def create_embedding(text: str) -> list[float]:
    response = client.embeddings.create(
        model="text-embedding-3-small",
        input=text,
    )

    return response.data[0].embedding

