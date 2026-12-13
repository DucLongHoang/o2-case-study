import os

import httpx
import streamlit as st

API_URL = os.environ.get("API_URL", "http://localhost:8000")
EXAMPLES = [
    "What is the phone number of the O2 store in OC Metropole Zličín?",
    "Je prodejna O2 na Smíchově dnes otevřená?",
]
AVATARS = {"user": ":material/person:", "assistant": ":material/storefront:"}

st.set_page_config(page_title="O2 store assistant", page_icon="💬", layout="centered")

st.title("O2 store assistant")
st.caption("Phone numbers, e-mails and opening hours of O2 stores in the Czech Republic.")

if "messages" not in st.session_state:
    st.session_state.messages = []


def ask(question: str) -> dict:
    response = httpx.post(f"{API_URL}/ask", json={"question": question}, timeout=60)
    response.raise_for_status()
    return response.json()


def show_answer(message: dict) -> None:
    st.markdown(message["content"])
    with st.expander("Stores searched"):
        st.markdown("  \n".join(message["sources"]))
        st.caption(f"Answered by version {message['version']}")


for message in st.session_state.messages:
    with st.chat_message(message["role"], avatar=AVATARS[message["role"]]):
        if message["role"] == "assistant":
            show_answer(message)
        else:
            st.markdown(message["content"])

question = st.chat_input("Ask about an O2 store")

if not st.session_state.messages and not question:
    st.markdown("**Try asking**")
    for example in EXAMPLES:
        if st.button(example, use_container_width=True):
            question = example

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    try:
        with st.spinner("Searching the stores"):
            body = ask(question)
    except httpx.HTTPError:
        st.session_state.messages.pop()
        st.error("The assistant is not available right now. Please try again in a moment.")
    else:
        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": body["answer"],
                "sources": [source["name"] for source in body["sources"][:3]],
                "version": body["version"],
            }
        )
        st.rerun()
