import os
import uuid

import streamlit as st

# On Streamlit Cloud the key comes from "Secrets". On your laptop it comes from .env
try:
    os.environ["GROQ_API_KEY"] = st.secrets["GROQ_API_KEY"]
except Exception:
    pass

# These imports must come after the key is set
from app.agent import approve, ask_agent
from app.database import create_database


@st.cache_resource
def prepare_database():
    create_database()  # runs once when the app starts


prepare_database()

st.title("AI Customer Support Agent")
st.caption("Demo shop. For approval requests, you play the staff member.")

# Each visitor gets a separate conversation
if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())
    st.session_state.history = []

history = st.session_state.history


def run(function, value):
    try:
        with st.spinner("Checking..."):
            return function(value, thread_id=st.session_state.thread_id)
    except Exception as error:
        print(error)  # the details appear in the app logs
        st.session_state.thread_id = str(uuid.uuid4())  # start a clean conversation
        return "Something went wrong. Please ask again in a minute."


question = st.chat_input("Ask about your order or our policies", max_chars=300)
if question:
    history.append(("user", question))
    history.append(("assistant", run(ask_agent, question)))

for role, text in history:
    st.chat_message(role).write(text)

if history and history[-1][1].startswith("WAITING FOR APPROVAL"):
    st.warning("Staff approval needed")
    yes_column, no_column = st.columns(2)
    approved = None
    if yes_column.button("Approve"):
        approved = True
    if no_column.button("Reject"):
        approved = False
    if approved is not None:
        history.append(("assistant", run(approve, approved)))
        st.rerun()