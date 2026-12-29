import os
import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

st.title("AI Customer Support Agent")

if "history" not in st.session_state:
    st.session_state.history = []


def call_api(path, data):
    try:
        response = requests.post(f"{API_URL}{path}", json=data, timeout=60)
        response.raise_for_status()
        return response.json()["answer"]
    except requests.RequestException as error:
        return f"Could not reach the API: {error}"


question = st.chat_input("Ask about your order or our policies")
if question:
    st.session_state.history.append(("user", question))
    st.session_state.history.append(("assistant", call_api("/chat", {"question": question})))

for role, text in st.session_state.history:
    st.chat_message(role).write(text)

history = st.session_state.history
if history and history[-1][1].startswith("WAITING FOR APPROVAL"):
    st.warning("Staff approval needed")
    yes_column, no_column = st.columns(2)
    approved = None
    if yes_column.button("Approve"):
        approved = True
    if no_column.button("Reject"):
        approved = False
    if approved is not None:
        history.append(("assistant", call_api("/approve", {"approved": approved})))
        st.rerun()