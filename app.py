"""
app.py - the Streamlit web interface.

Run locally with:   streamlit run app.py
"""

import os

import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

from rag import Retriever, ask_llm, build_messages, chunk_pages, extract_pages

load_dotenv()  # reads .env when running locally


def get_setting(name: str, default: str = "") -> str:
    """Read a setting from Streamlit secrets (cloud) or environment variables (local)."""
    try:
        if name in st.secrets:
            return str(st.secrets[name])
    except Exception:
        pass  # no secrets file - that's fine locally
    return os.getenv(name, default)


API_KEY = get_setting("LLM_API_KEY")
BASE_URL = get_setting("LLM_BASE_URL") or None  # None = OpenAI's default URL
MODEL = get_setting("LLM_MODEL")

st.set_page_config(page_title="Chat with your PDF", page_icon="📄")
st.title("📄 Chat with your PDF")
st.caption("Upload a PDF, ask questions, get answers with page citations.")

# --- Sidebar ---------------------------------------------------------------
with st.sidebar:
    st.header("Settings")
    uploaded = st.file_uploader("Upload a PDF", type="pdf")
    top_k = st.slider("Sources per answer", 1, 8, 4)
    show_sources = st.checkbox("Show sources under answers", value=True)
    if st.button("Clear chat"):
        st.session_state.messages = []
    st.divider()
    st.caption(f"Model: `{MODEL or 'not set'}`")

if not API_KEY or not MODEL:
    st.error(
        "Missing settings. Set `LLM_API_KEY` and `LLM_MODEL` in a `.env` file "
        "(local) or in Streamlit secrets (cloud). See docs/SETUP.md."
    )
    st.stop()

client = OpenAI(api_key=API_KEY, base_url=BASE_URL)


@st.cache_resource(show_spinner="Reading your PDF...")
def build_retriever(file_bytes: bytes, file_name: str) -> Retriever:
    """Index the PDF once and cache it (re-runs only when a new file is uploaded)."""
    import io
    pages = extract_pages(io.BytesIO(file_bytes))
    return Retriever(chunk_pages(pages))


if uploaded is None:
    st.info("👈 Upload a PDF in the sidebar to get started.")
    st.stop()

try:
    retriever = build_retriever(uploaded.getvalue(), uploaded.name)
except ValueError as e:
    st.error(str(e))
    st.stop()

st.success(f"Loaded **{uploaded.name}** ({len(retriever.chunks)} chunks)")

# --- Chat ------------------------------------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []  # [{"role": ..., "content": ..., "sources": [...]}]

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if question := st.chat_input("Ask something about the document"):
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    sources = retriever.search(question, k=top_k)
    history = [
        {"role": m["role"], "content": m["content"]}
        for m in st.session_state.messages[:-1]
    ]
    messages = build_messages(question, sources, history)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                answer = ask_llm(client, MODEL, messages)
            except Exception as e:
                answer = f"⚠️ The LLM request failed: {e}"
        st.markdown(answer)
        if show_sources and sources:
            with st.expander("Sources"):
                for i, c in enumerate(sources, start=1):
                    st.markdown(f"**[{i}] Page {c.page}**")
                    st.caption(c.text)

    st.session_state.messages.append({"role": "assistant", "content": answer})
