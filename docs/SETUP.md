# Setup guide (run it on your computer)

## 1. Install the basics

- **Python 3.10 or newer**: https://www.python.org/downloads/ (on Windows, tick "Add Python to PATH")
- **Git**: https://git-scm.com/downloads
- A code editor, e.g. **VS Code**

Check they work:

```bash
python --version
git --version
```

## 2. Get the code

If it's already on your GitHub:

```bash
git clone https://github.com/YOUR-USERNAME/chat-with-pdf.git
cd chat-with-pdf
```

Or just unzip the project folder and `cd` into it.

## 3. Create a virtual environment

This keeps the project's packages separate from the rest of your computer.

```bash
python -m venv .venv
```

Activate it (do this every time you open a new terminal):

| OS | Command |
|----|---------|
| macOS / Linux | `source .venv/bin/activate` |
| Windows (PowerShell) | `.venv\Scripts\Activate.ps1` |
| Windows (cmd) | `.venv\Scripts\activate.bat` |

You'll see `(.venv)` at the start of your prompt.

## 4. Install packages

```bash
pip install -r requirements.txt
```

## 5. Choose an LLM and add your settings

Copy the template:

```bash
cp .env.example .env        # Windows: copy .env.example .env
```

Open `.env` and fill it in. Pick **one** option:

### Option A: OpenAI (or another hosted provider)
1. Create an account with the provider and generate an API key.
2. In `.env`:
   ```
   LLM_API_KEY=your-key
   LLM_MODEL=a-model-name-from-their-docs
   LLM_BASE_URL=
   ```
   For a non-OpenAI provider, set `LLM_BASE_URL` to its "OpenAI-compatible" URL (check its docs).

### Option B: Ollama (free, runs on your computer)
1. Install Ollama: https://ollama.com
2. Download a model, e.g. `ollama pull llama3.2` (any chat model from their library works)
3. In `.env`:
   ```
   LLM_API_KEY=ollama
   LLM_MODEL=llama3.2
   LLM_BASE_URL=http://localhost:11434/v1
   ```
   > Ollama runs only on your machine, so it **won't work** once deployed to the cloud. Use Option A for deployment.

## 6. Run it

```bash
streamlit run app.py
```

Your browser opens at http://localhost:8501. Upload a PDF and ask away.

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `Missing settings` error | `.env` is missing or `LLM_API_KEY` / `LLM_MODEL` is empty |
| `No text found` | The PDF is scanned images. Try a PDF where you can select the text |
| `401` / authentication error | Wrong API key |
| `404` / model not found | Wrong model name for your provider |
| `streamlit: command not found` | Activate your virtual environment first |
| Answers miss obvious info | Increase "Sources per answer" in the sidebar |
