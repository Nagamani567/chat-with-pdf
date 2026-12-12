# Deploy guide: GitHub + Streamlit Community Cloud (free)

**Important:** GitHub stores your code, but GitHub Pages can only host static websites (HTML/JS), so it can't run a Python app. Instead we use **Streamlit Community Cloud**, which is free, connects to your GitHub repo, and redeploys automatically every time you push.

```
your computer ──git push──► GitHub repo ──auto deploy──► Streamlit Cloud ──► public URL
```

---

## Part 1: Put the code on GitHub

### 1. Create a GitHub account
https://github.com/signup

### 2. Create an empty repository
1. Click **+** (top right) → **New repository**
2. Name: `chat-with-pdf`
3. Set to **Public** (required for the free Streamlit tier)
4. **Don't** tick "Add a README" (we already have one)
5. Click **Create repository**

### 3. Push your code

In a terminal inside the project folder:

```bash
git init
git add .
git commit -m "Initial commit: chat with PDF app"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/chat-with-pdf.git
git push -u origin main
```

> **Sign-in prompt?** GitHub no longer accepts your password in the terminal. Either install the GitHub CLI and run `gh auth login`, or create a **Personal Access Token** (GitHub → Settings → Developer settings → Personal access tokens) and paste it as the password.

### 4. Check that your secrets are NOT on GitHub
Open your repo in the browser. You should **not** see a `.env` file. If you do, delete it from GitHub immediately and **create a new API key** (the old one is exposed).

### 5. Check the tests
Click the **Actions** tab. You should see a green ✅ "tests" run. That's the CI workflow in `.github/workflows/ci.yml`.

---

## Part 2: Deploy on Streamlit Community Cloud

### 1. Sign in
Go to https://share.streamlit.io and sign in **with GitHub**. Allow it to access your repos.

### 2. Create the app
1. Click **Create app** → **Deploy a public app from GitHub**
2. Repository: `YOUR-USERNAME/chat-with-pdf`
3. Branch: `main`
4. Main file path: `app.py`
5. (Optional) Pick a custom URL like `my-pdf-chat`

### 3. Add your secrets
Click **Advanced settings** → **Secrets** and paste:

```toml
LLM_API_KEY = "your-real-key"
LLM_MODEL = "your-model-name"
LLM_BASE_URL = ""
```

(Same format as `.streamlit/secrets.toml.example`.)

### 4. Deploy
Click **Deploy**. The first build takes a few minutes. You'll get a URL like `https://my-pdf-chat.streamlit.app`.

### 5. Add the link to your README
Edit `README.md`, replace `YOUR-USERNAME` and the demo link, then:

```bash
git add README.md
git commit -m "Add live demo link"
git push
```

Streamlit redeploys automatically.

---

## Updating the app later

```bash
# make changes...
git add .
git commit -m "Describe what you changed"
git push
```

That's it. Tests run on GitHub and the live app updates itself.

## ⚠️ Cost and safety

- Your app is public, so **anyone with the link uses your API key's credits**. Set a monthly spending limit in your LLM provider's dashboard.
- Never paste your key into code. Keep it in `.env` (local) or Streamlit Secrets (cloud).
- If a key ever leaks, revoke it and create a new one.

## Deploy troubleshooting

| Problem | Fix |
|---------|-----|
| `ModuleNotFoundError` | Package missing from `requirements.txt` |
| `Missing settings` on the live app | Secrets not added. Go to App → Settings → Secrets |
| App "sleeping" | Free apps sleep when unused. Click to wake it |
| Push rejected | Run `git pull origin main --rebase` then push again |
