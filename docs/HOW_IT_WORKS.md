# How it works

This app uses **RAG: Retrieval-Augmented Generation**. It's the most common pattern in real-world LLM apps.

## The problem RAG solves

LLMs don't know what's in *your* PDF, and a long PDF may not fit in a single prompt. Even if it does, sending everything every time is slow and expensive. So instead of sending the whole document, we send **only the relevant parts**.

## Step by step (with where to find it in `rag.py`)

### 1. Extract text: `extract_pages()`
`pypdf` reads each page and returns its text along with the page number, which we keep for citations.

### 2. Chunk: `chunk_pages()`
Each page is cut into pieces of about 800 characters, with 150 characters of **overlap** so sentences cut at a boundary still appear whole in one of the chunks.

Try changing `chunk_size`: smaller chunks are more precise but have less context, and larger chunks give more context but more noise.

### 3. Index and retrieve: `Retriever`
We use **TF-IDF**, which scores words by how important they are to a chunk (common words like "the" count for little, rare specific words count a lot). The question is scored the same way, and we pick the chunks with the highest **cosine similarity** (how closely the word patterns match).

TF-IDF matches **words**, not **meaning**: "car" won't match "automobile". That's the first thing to upgrade (see below).

### 4. Prompt: `build_messages()`
The LLM receives:
- a **system prompt** with rules (use only the sources, cite them, admit when it doesn't know)
- the last few chat turns (so follow-ups like "tell me more" work)
- the numbered source chunks and the question

### 5. Generate: `ask_llm()`
Calls any OpenAI-compatible chat API. `temperature=0.2` keeps answers focused and factual.

## Upgrade path (great next learning steps)

### Level 2: Semantic search with embeddings
Replace TF-IDF with an embedding model so the search understands meaning:

```bash
pip install sentence-transformers
```

```python
from sentence_transformers import SentenceTransformer
import numpy as np

model = SentenceTransformer("all-MiniLM-L6-v2")
chunk_vecs = model.encode([c.text for c in chunks], normalize_embeddings=True)
q_vec = model.encode([question], normalize_embeddings=True)[0]
best = np.argsort(chunk_vecs @ q_vec)[::-1][:k]
```

Note that this pulls in PyTorch, which is a large download and may be slow on free hosting.

### Level 3: Hybrid search
Combine TF-IDF/BM25 (good at exact terms, names, codes) with embeddings (good at meaning). Average or rank-fuse the two scores.

### Level 4: Evaluation
Write 20–50 questions about a PDF where you know the answers. Measure:
- **Retrieval hit rate**: did the right page appear in the top-k sources?
- **Answer accuracy**: is the answer correct? (Check by hand, or ask an LLM to grade.)

Then change one thing (chunk size, k, search method) and see if the numbers go up. This is what makes a project stand out.

### Level 5: A vector database
For many documents, store embeddings in Chroma, FAISS, or Postgres + pgvector instead of in memory.
