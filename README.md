# ORION

ORION is a private, local development project for a personal AI assistant. You can type messages in Streamlit or speak to ORION in your browser. The project shows how a Python backend connects an API, a database, and AI services.

## Features

- **Text chat.** ORION saves user messages and assistant replies in the database.
- **Long-term memory.** ORION looks for supported preferences and goals in text messages and saves them for later use.
- **RAG (retrieval-augmented generation).** ORION finds older text exchanges by meaning and gives them to the AI as extra context for its reply.
- **Realtime voice.** You can speak to ORION and hear its replies. Voice can use saved memory and search older text exchanges. ORION does not save voice conversations.

## Screenshots

### Chat and voice interface
![ORION interface](docs/images/orion-chat.png)

### Remembering an earlier conversation
![ORION conversation](docs/images/orion-rag.png)

### Semantic search with FastAPI
![ORION search API](docs/images/orion-search.png)

## Technology stack

| Area | Tools |
| --- | --- |
| Backend | Python, FastAPI for API endpoints, Pydantic for checking requests, and Uvicorn for running the API |
| Database | PostgreSQL on Supabase, the Supabase Python client, and pgvector for finding similar text |
| AI | OpenAI Responses API (`gpt-4.1-mini`), Embeddings API (`text-embedding-3-small`), and Realtime API (configured for `gpt-realtime-2.1`) |
| Frontend | Streamlit, HTML, CSS, JavaScript, and WebRTC for live browser audio |
| HTTP and settings | Requests for HTTP calls and python-dotenv for loading settings from `.env` |
| Tests | pytest, FastAPI TestClient, and Python's built-in mock tools |

## Architecture and data flow

- `app/routers/` defines the API endpoints. An endpoint is a URL that the client can call. Pydantic models in `app/models/` check the input.
- `app/services/` handles chat, memory, and voice search. `app/repositories/` reads and writes data in Supabase and calls the database search function.
- `app/clients/` connects to Supabase and handles OpenAI calls for text and embeddings. The voice router asks OpenAI directly for a temporary key.
- `frontend/` contains the Streamlit chat and the voice page that it embeds.

For each text message, Streamlit calls `POST /chat/`. The chat service finds or creates a shared conversation called `orion_main`. It searches for similar past exchanges, then saves the user message.

The service sends up to 20 recent messages, in order from oldest to newest, to the OpenAI Responses API. It also sends saved memory and any matches from the search. After saving the reply, it tries to prepare the exchange for future searches and save any useful memory. It logs errors in these last two steps and still returns the reply.

## Database and RAG

The [database schema](database/schema.sql) defines four tables. It turns on row-level security (RLS), a PostgreSQL feature that can control access to individual rows.

| Table | What it stores |
| --- | --- |
| `conversations` | An ID, title, and creation time for each conversation. |
| `messages` | User and assistant messages. Deleting a conversation also deletes its messages. |
| `memories` | Shared preferences and goals as key-value pairs, with a unique key and timestamps. ORION accepts only a fixed set of keys. |
| `message_embeddings` | The user message and assistant reply together, plus their embedding. The row is linked to the user message and is deleted with it. |

An **embedding** is a list of numbers that represents the meaning of text. ORION uses OpenAI to make embeddings with 1,536 numbers. pgvector lets PostgreSQL store and compare them.

The backend calls the `match_messages` database function through Supabase. It orders matches by cosine similarity, a score that measures how close two embeddings are, and skips scores below 0.50. Text chat asks for up to 15 matches. It skips matches whose message IDs are already in recent history and sends up to five to the model. Voice search returns up to five matches. Both searches can find matches across all stored text conversations.

## Realtime voice

1. The browser calls `POST /voice/session`. FastAPI asks OpenAI for a temporary key and returns it with saved memory.
2. After you allow microphone access, the browser uses the key to connect directly to OpenAI through WebRTC. This connection carries your microphone audio and the assistant's audio replies.
3. If the model calls its `search_memory` tool, the browser sends the query to `POST /voice/search`. It sends the matching text back to the model through the WebRTC data channel, which carries messages during the call.

**ORION saves text chat history and long-term memory. It does not save voice audio or transcripts or add them to the search database.**

## Local setup

Use Python 3.12 and run these commands from the main project folder. You need a Supabase project and OpenAI API access to use chat or voice.

1. Create a virtual environment and install the dependencies.

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements.txt
   ```

2. Run [`database/schema.sql`](database/schema.sql) once in the SQL Editor of a fresh Supabase development project. It creates the tables and the search function. The schema turns on RLS without adding access rules. Use a backend key that can bypass RLS, such as the Supabase service-role key.
3. Create a `.env` file in the main project folder. Replace the placeholders with your development settings. Keep `.env` out of Git.

   ```dotenv
   OPENAI_API_KEY=your_openai_api_key
   SUPABASE_URL=https://your-project-ref.supabase.co
   SUPABASE_KEY=your_server_side_supabase_key
   ```

4. Start FastAPI on the local address that the frontend uses.

   ```bash
   python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
   ```

5. Open a second terminal and activate the same virtual environment. Start Streamlit and open `http://127.0.0.1:8501`.

   ```bash
   python -m streamlit run frontend/streamlit_app.py --server.address 127.0.0.1
   ```

   If the voice panel cannot use your microphone, open `http://127.0.0.1:8000/voice/ui` directly.

## API endpoints

Open `http://127.0.0.1:8000/docs` to explore the API. Send POST request bodies as JSON where shown.

| Method | Path | Request body | What it returns |
| --- | --- | --- | --- |
| GET | `/health` | — | `{"status":"ok"}` when FastAPI responds. |
| POST | `/chat/` | `{"message":"Hello, ORION"}` | `{"reply":"..."}` from the shared `orion_main` conversation. |
| POST | `/conversations/` | `{"title":"Demo"}` | The new conversation row, including `id`, `title`, and `created_at`. |
| POST | `/memory/extract` | `{"message":"I prefer short answers"}` | A list of suggested `key` and `value` pairs. This endpoint only returns suggestions. |
| POST | `/voice/session` | — | The OpenAI session response with the temporary key in `value` and saved memory in `memory_context`. |
| POST | `/voice/search` | `{"query":"What did we discuss earlier?"}` | `{"context":"..."}` with the matching text joined by newlines. If nothing matches, the string is empty. |
| GET | `/voice/ui` | — | The HTML voice page. |
| GET | `/voice-assets/{path}` | — | Files used by the voice page, such as CSS and JavaScript. |

Creating a row through `/conversations/` does not change the shared conversation used by `/chat/`.

FastAPI returns HTTP 422 when a request body fails validation. Chat and memory extraction accept 1–2,000 characters after trimming whitespace from both ends. Conversation titles accept 1–100 characters. Voice queries accept 1–1,000 characters.

## Testing

Run the tests from the main project folder with the virtual environment active.

```bash
OPENAI_API_KEY=placeholder SUPABASE_URL=https://example.supabase.co SUPABASE_KEY=placeholder python -m pytest -q
```

The clients need these settings when Python imports the application. The tests replace external calls with test versions, so no live OpenAI or Supabase service is needed.

The tests check successful requests and input errors for the chat and conversation endpoints. They also check conversation creation, message saving and loading, RAG context passed to the model, and reply handling when saving an embedding fails. The tests do not check a live database or a WebRTC call.

## Known limitations and security

- **ORION is a private, local development project and is not ready for public deployment.** It has no authentication, so it cannot check who is using it. It has no user separation, so everyone who can reach the API shares the same chat and memory. It has no rate limiting, so it does not control how often someone can send requests.
- Anyone who can reach the API can search stored text and request a voice session that returns saved memory and a temporary key. Keep the OpenAI key and the Supabase backend key on the server. The Supabase backend key can bypass RLS.
- Saved text messages, memories, and embeddings may contain private information. ORION sends text and relevant saved context to OpenAI. During a voice session, the browser sends microphone audio directly to OpenAI.
- Text chat depends on both Supabase and OpenAI. If the OpenAI request for a reply fails after ORION saves the user message, the database can contain that message without an assistant reply. Saving memory or an embedding can also fail after ORION has saved the reply.
