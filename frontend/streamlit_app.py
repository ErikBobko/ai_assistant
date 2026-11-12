
import streamlit as st
import requests


st.title("My AI Assistant")
st.write("Hello World")

# FRONTEND: Inicializuje históriu správ počas relácie.
if "messages" not in st.session_state:
    st.session_state.messages = []


# FRONTEND: Vytvorí novú konverzáciu, ak ešte neexistuje.
if "conversation_id" not in st.session_state:
    response = requests.post(
        "http://127.0.0.1:8000/conversations/",
        json={"title": "AI Assistant"},
        timeout=10
    )

    response.raise_for_status()
    conversation = response.json()

    st.session_state.conversation_id = conversation["id"]


# FRONTEND: Zobrazí všetky uložené správy.
for item in st.session_state.messages:
    with st.chat_message(item["role"]):
        st.write(item["content"])


# FRONTEND: Zachytí novú správu používateľa.
message = st.chat_input("Write a message")

if message:

    # FRONTEND: Uloží správu používateľa do histórie.
    st.session_state.messages.append({
        "role": "user",
        "content": message
    })

    # FRONTEND: Zobrazí správu používateľa.
    with st.chat_message("user"):
        st.write(message)

    # FRONTEND: Odošle správu do FastAPI backendu.
    response = requests.post(
        "http://127.0.0.1:8000/chat/",
        json={
            "message": message,
            "conversation_id": st.session_state.conversation_id
        },
        timeout=30
    )

    # FRONTEND: Skontroluje odpoveď a získa text AI asistenta.
    response.raise_for_status()
    data = response.json()
    ai_reply = data["reply"]

    # FRONTEND: Uloží odpoveď asistenta do histórie.
    st.session_state.messages.append({
        "role": "assistant",
        "content": ai_reply
    })

    # FRONTEND: Zobrazí odpoveď asistenta.
    with st.chat_message("assistant"):
        st.write(ai_reply)
