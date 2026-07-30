# 🚀 Deploy in 5 Minutes

## Option 1: Run Locally

```bash
# Install
pip install -r requirements.txt

# Setup
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY

# Run
streamlit run app.py
```

Open http://localhost:8501

---

## Option 2: Deploy to Hugging Face Spaces (Recommended)

**Fastest. Free. Works perfectly.**

1. Go to https://huggingface.co/new-space
2. Name: `agentic-rag` (or your name)
3. License: MIT
4. Space SDK: **Streamlit**
5. Click "Create Space"
6. In the **Files** tab, upload all files from this folder
   - (Or connect your GitHub repo)
7. Go to **Settings** → **Repository secrets**
8. Add secret: `OPENAI_API_KEY` = `sk-your-key`
9. Wait 1-2 minutes for deploy
10. Share the Space URL on your resume

---

## Option 3: Deploy to Render.com

**More control, also free tier.**

1. Push this to GitHub first:
   ```bash
   git init
   git add .
   git commit -m "Agentic RAG"
   git push -u origin main
   ```

2. Go to https://render.com
3. Click "New +" → "Web Service"
4. Connect your GitHub repo
5. Build command: `pip install -r requirements.txt`
6. Start command: `streamlit run app.py --server.port 10000`
7. Add environment variable: `OPENAI_API_KEY` = `sk-your-key`
8. Deploy

---

## Option 4: Run with Docker

```bash
docker build -t agentic-rag .
docker run -p 8501:8501 -e OPENAI_API_KEY=sk-your-key agentic-rag
```

(Dockerfile not included, but this would work)

---

## Testing It Works

Once deployed, ask these questions:

1. **"What tech stack do we use?"**
   - Should mention Python, FastAPI, PostgreSQL

2. **"What are code review requirements?"**
   - Should mention 1 reviewer, business day

3. **"Why did we move from Pinecone?"**
   - Should mention LanceDB in architecture-decisions.md

If it answers with citations, you're good. 

---

## Troubleshooting

### Error: "OPENAI_API_KEY not set"
→ Check `.env` file has your key, or set as environment variable

### Error: "No module named 'streamlit'"
→ Run `pip install -r requirements.txt`

### Error: "sqlite3: database is locked"
→ The app created conversations.db. Delete it and restart.

### Error: "No matches found"
→ Try a simpler query. Grep is case-insensitive but needs valid patterns.

---

## Quick Links

- **Study Guide:** Read `STUDY_GUIDE.md` before interviews
- **Code:** `app.py` is the web UI
- **Tools:** `tools_pure_python.py` is the search logic
- **Evaluation:** Run `python evaluate.py` to see quality metrics

---

**That's it. Deploy in 5 min. Share the link. Done.** ✅
