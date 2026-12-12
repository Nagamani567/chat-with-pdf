"""
rag.py - the "brain" of the app.

RAG = Retrieval-Augmented Generation:
  1. Read the PDF and split it into small chunks.
  2. When a question comes in, find the chunks most related to it (retrieval).
  3. Send only those chunks + the question to the LLM (generation).

This file has no Streamlit code, so you can test and reuse it on its own.
"""

from __future__ import annotations

from dataclasses import dataclass

from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# ---------------------------------------------------------------------------
# 1. Reading and chunking
# ---------------------------------------------------------------------------

@dataclass
class Chunk:
    text: str
    page: int  # 1-based page number, so we can cite it


def extract_pages(pdf_file) -> list[tuple[int, str]]:
    """Return [(page_number, text), ...] for every page that has text.

    `pdf_file` can be a file path or a file-like object (like a Streamlit upload).
    """
    reader = PdfReader(pdf_file)
    pages = []
    for i, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        if text:
            pages.append((i, text))
    return pages


def chunk_pages(
    pages: list[tuple[int, str]],
    chunk_size: int = 800,
    overlap: int = 150,
) -> list[Chunk]:
    """Split each page into overlapping chunks of about `chunk_size` characters.

    Overlap means a sentence cut at the end of one chunk also appears at the
    start of the next one, so we don't lose meaning at the boundaries.
    """
    if overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size")

    chunks: list[Chunk] = []
    step = chunk_size - overlap
    for page_num, text in pages:
        text = " ".join(text.split())  # collapse messy PDF whitespace
        for start in range(0, len(text), step):
            piece = text[start:start + chunk_size].strip()
            if piece:
                chunks.append(Chunk(text=piece, page=page_num))
            if start + chunk_size >= len(text):
                break
    return chunks


# ---------------------------------------------------------------------------
# 2. Retrieval
# ---------------------------------------------------------------------------

class Retriever:
    """Finds the chunks most similar to a question.

    Uses TF-IDF (word-importance scores) - fast, free, and needs no API key.
    See docs/HOW_IT_WORKS.md for how to upgrade to embeddings later.
    """

    def __init__(self, chunks: list[Chunk]):
        if not chunks:
            raise ValueError("No text found. Is the PDF scanned images only?")
        self.chunks = chunks
        self.vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        self.matrix = self.vectorizer.fit_transform(c.text for c in chunks)

    def search(self, question: str, k: int = 4) -> list[Chunk]:
        query_vec = self.vectorizer.transform([question])
        scores = cosine_similarity(query_vec, self.matrix)[0]
        best = scores.argsort()[::-1][:k]
        return [self.chunks[i] for i in best if scores[i] > 0]


# ---------------------------------------------------------------------------
# 3. Prompting and asking the LLM
# ---------------------------------------------------------------------------

SYSTEM_PROMPT = """You answer questions about a document.
Rules:
- Use ONLY the numbered sources below. Do not use outside knowledge.
- After each fact, cite its source like [1] or [2].
- If the sources don't contain the answer, say: "I couldn't find that in the document."
- Be concise."""


def build_messages(question: str, sources: list[Chunk], history: list[dict] | None = None) -> list[dict]:
    """Build the chat messages we send to the LLM."""
    if sources:
        context = "\n\n".join(
            f"[{i}] (page {c.page})\n{c.text}" for i, c in enumerate(sources, start=1)
        )
    else:
        context = "(no relevant sources found)"

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages += (history or [])[-6:]  # keep the last few turns for follow-up questions
    messages.append({
        "role": "user",
        "content": f"Sources:\n{context}\n\nQuestion: {question}",
    })
    return messages


def ask_llm(client, model: str, messages: list[dict]) -> str:
    """Send messages to any OpenAI-compatible chat API and return the reply text."""
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=0.2,  # low = more factual, less creative
    )
    return response.choices[0].message.content
