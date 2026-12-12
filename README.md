# 📄 Chat with your PDF

A beginner-friendly LLM app: upload a PDF, ask questions in plain English, and get answers **with page citations**. Built with Python and Streamlit using **RAG** (Retrieval-Augmented Generation).

![tests](https://github.com/YOUR-USERNAME/chat-with-pdf/actions/workflows/ci.yml/badge.svg)

**Live demo:** _add your Streamlit link here after deploying_

## Features

- 📤 Upload any text-based PDF
- 💬 Chat interface with follow-up questions
- 🔎 Finds the most relevant passages before answering (RAG)
- 📌 Cites sources like `[1]` with page numbers, and shows the passages used
- 🙅 Says "I couldn't find that" instead of making things up
- 🔌 Works with OpenAI or any OpenAI-compatible API, including **Ollama** (free, local)

## How it works

```
PDF ──► extract text ──► split into chunks ──► TF-IDF index
                                                   │
Question ─────────────────────────────► find top-k chunks
                                                   │
                         prompt = rules + chunks + question
                                                   │
                                                  LLM ──► answer with [1] [2] citations
```

More detail: [docs/HOW_IT_WORKS.md](docs/HOW_IT_WORKS.md)

## Quick start

```bash
git clone https://github.com/YOUR-USERNAME/chat-with-pdf.git
cd chat-with-pdf
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # Windows: copy .env.example .env
# edit .env and add your API key + model name
streamlit run app.py
```

Full guide: [docs/SETUP.md](docs/SETUP.md)

## Deploy

Free hosting on Streamlit Community Cloud, straight from this GitHub repo: [docs/DEPLOY.md](docs/DEPLOY.md)

## Project structure

```
chat-with-pdf/
├── app.py                  # Streamlit web UI
├── rag.py                  # PDF reading, chunking, retrieval, prompting
├── tests/test_rag.py       # Unit tests (run: pytest)
├── requirements.txt        # Python dependencies
├── .env.example            # Template for local settings
├── .streamlit/
│   └── secrets.toml.example  # Template for cloud settings
├── .github/workflows/ci.yml  # Runs tests on every push
└── docs/
    ├── SETUP.md
    ├── DEPLOY.md
    └── HOW_IT_WORKS.md
```

## Running tests

```bash
pip install pytest
pytest
```

## Roadmap / ideas to extend

- [ ] Swap TF-IDF for embeddings (semantic search)
- [ ] Support multiple PDFs at once
- [ ] Stream answers word-by-word
- [ ] Add an evaluation set of questions and measure accuracy
- [ ] OCR for scanned PDFs

## Tech stack

Python · Streamlit · pypdf · scikit-learn · OpenAI Python SDK

## License

MIT, see [LICENSE](LICENSE).
