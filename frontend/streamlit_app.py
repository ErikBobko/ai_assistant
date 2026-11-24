
import streamlit as st
import requests
from pathlib import Path
import streamlit.components.v1 as components


st.set_page_config(
    page_title="ORION | AI Assistant",
    page_icon="🔵",
    layout="wide",
    initial_sidebar_state="collapsed"
)



# FRONTEND: Načíta vzhľad aplikácie zo samostatného CSS súboru.
css_path = Path(__file__).parent / "assets" / "style.css"

st.markdown(
    f"<style>{css_path.read_text(encoding='utf-8')}</style>",
    unsafe_allow_html=True
)

# FRONTEND: Načíta a zobrazí animovaný svetelný kruh.
orb_path = Path(__file__).parent / "assets" / "orion_orb.html"

components.html(
    orb_path.read_text(encoding="utf-8"),
    height=330,
    scrolling=False
)



# FRONTEND: Inicializuje históriu správ počas relácie.
if "messages" not in st.session_state:
    st.session_state.messages = []


# FRONTEND: Zobrazí všetky uložené správy.
for item in st.session_state.messages:
    with st.chat_message(item["role"]):
        st.write(item["content"])


# FRONTEND: Zachytí novú správu používateľa.
message = st.chat_input("Write a message")

if message:

    # FRONTEND: Zobrazí správu používateľa.
    with st.chat_message("user"):
        st.write(message)



    try:
        response = requests.post(
            "http://127.0.0.1:8000/chat/",
            json={"message": message},
            timeout=30
        )

        response.raise_for_status()
        data = response.json()
        ai_reply = data["reply"]

    except (requests.RequestException, ValueError, KeyError):
        st.error("Nepodarilo sa spojiť s ORION backendom.")
        st.stop()


    # FRONTEND: Po úspešnej odpovedi uloží obe správy do histórie.
    st.session_state.messages.append({
        "role": "user",
        "content": message
    })

    # FRONTEND: Uloží odpoveď asistenta do histórie.
    st.session_state.messages.append({
        "role": "assistant",
        "content": ai_reply
    })

    # FRONTEND: Zobrazí odpoveď ORIONA.
    with st.chat_message("assistant"):
        st.write(ai_reply)

