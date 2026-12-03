# Web demo (Vercel)

A light version of the Banking Policy RAG Assistant that runs on Vercel.
It reads the same policy PDFs and shows every answer with document, version and page.

**Why a separate version?** Vercel cannot run Streamlit, a local Ollama model or PyTorch embeddings.
This demo replaces them with a prebuilt text index and a keyword search (BM25). The main app in `app/` is unchanged.

| | Main app (`app/`) | Web demo (`web-demo/`) |
|---|---|---|
| Interface | Streamlit | HTML page |
| Search | Embeddings + Chroma | Keyword search (BM25) |
| Answer writer | Ollama (local) | Shows the best passages. Optional: a free hosted model writes the answer |
| Runs on | Your PC | Vercel (free) |

## How it works

1. `build_index.py` reads the PDFs and saves all text pieces in `data/chunks.json` (run once, already included).
2. `api/ask.py` is the Vercel function. It scores every piece against the question, ignores superseded versions, and returns the top 3 with their sources.
3. `index.html` is the chat page.

It never approves a customer: questions with "approve" get a refusal.

## Deploy on Vercel

1. Vercel -> **Add New** -> **Project** -> import this GitHub repo.
2. **Root Directory:** `web-demo`. Framework preset: **Other**.
3. Click **Deploy**. No settings needed.
4. Optional, for written answers: add the environment variable `GROQ_API_KEY` (free key from console.groq.com) and redeploy.

## Update the index after changing the PDFs

```
pip install pypdf
python web-demo/build_index.py
```
Then commit `web-demo/data/chunks.json` and push.

## Known limits

- Keyword search does not understand meaning. Some questions return the right document in 2nd or 3rd place.
- Without the optional model, the demo shows evidence passages and cannot say "not enough evidence" for every off-topic question.
