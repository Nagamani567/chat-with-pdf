"""Tests for rag.py. Run with:  pytest"""

import pytest

from rag import Chunk, Retriever, ask_llm, build_messages, chunk_pages


def test_chunking_splits_long_pages_with_overlap():
    pages = [(1, "a" * 2000)]
    chunks = chunk_pages(pages, chunk_size=800, overlap=100)
    assert len(chunks) == 3
    assert all(c.page == 1 for c in chunks)
    assert all(len(c.text) <= 800 for c in chunks)


def test_chunking_keeps_page_numbers():
    chunks = chunk_pages([(1, "first page"), (5, "fifth page")])
    assert [c.page for c in chunks] == [1, 5]


def test_bad_overlap_raises():
    with pytest.raises(ValueError):
        chunk_pages([(1, "text")], chunk_size=100, overlap=100)


def test_retriever_finds_relevant_chunk():
    chunks = [
        Chunk("The refund policy allows returns within 30 days.", page=2),
        Chunk("Our office is open Monday to Friday.", page=3),
        Chunk("Shipping takes five business days.", page=4),
    ]
    results = Retriever(chunks).search("How many days do I have to return an item for a refund?", k=1)
    assert results[0].page == 2


def test_retriever_rejects_empty_pdf():
    with pytest.raises(ValueError):
        Retriever([])


def test_messages_include_sources_and_question():
    msgs = build_messages("What is X?", [Chunk("X is a letter.", page=7)])
    assert msgs[0]["role"] == "system"
    assert "[1] (page 7)" in msgs[-1]["content"]
    assert "What is X?" in msgs[-1]["content"]


def test_ask_llm_with_fake_client():
    class FakeClient:
        class chat:
            class completions:
                @staticmethod
                def create(**kwargs):
                    class R:
                        choices = [type("C", (), {"message": type("M", (), {"content": "hi [1]"})})]
                    return R

    assert ask_llm(FakeClient, "any-model", [{"role": "user", "content": "hi"}]) == "hi [1]"
