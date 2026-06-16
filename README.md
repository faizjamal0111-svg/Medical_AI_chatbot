# 🩺 Medical AI Chatbot

A Chrome extension that answers medical questions, grounded in real medical
textbooks using **RAG** (Retrieval-Augmented Generation). Built with LangChain,
Google Gemini, ChromaDB, and FastAPI.

Ask a question → the backend finds the most relevant passages from your medical
books → Gemini answers using *only* that context → you get an answer **with the
book and page it came from**.

> ⚠️ **Educational project only.** This is not a substitute for professional
> medical advice. Always consult a qualified healthcare professional.

## How it works

```
Chrome extension popup  ──HTTP──►  FastAPI backend (/chat)
                                       │
                                       ├─ embed the question   (local MiniLM model)
                                       ├─ search ChromaDB       (top-k similar chunks)
                                       ├─ stuff chunks into a grounded prompt
                                       └─ Gemini answers from that context
                                       ◄── { reply, sources }
```

## Tech stack

| Part | Choice |
|------|--------|
| LLM | Google Gemini (`gemini-flash-latest`) via `langchain-google-genai` |
| Embeddings | **Local** HuggingFace `sentence-transformers/all-MiniLM-L6-v2` (no API quota) |
| Vector DB | ChromaDB (persisted locally) |
| Backend | FastAPI + Uvicorn |
| Frontend | Chrome Extension (Manifest V3 popup) |

## Project layout

```
backend/
  main.py            # FastAPI app — /chat endpoint (retrieval + Gemini)
  ingest.py          # one-time: PDFs → chunks → embeddings → ChromaDB
  books/             # your medical PDFs (you provide — gitignored)
  chroma_db/         # generated vector store (gitignored)
  .env               # GOOGLE_API_KEY (gitignored — never commit!)
  .env.example       # template
extension/
  manifest.json
  popup.html / popup.css / popup.js
requirements.txt
ROADMAP.md
```

## Setup

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Add your Gemini API key
Copy the template and paste your key (get one at https://aistudio.google.com/apikey):
```bash
cp backend/.env.example backend/.env
# then edit backend/.env:
# GOOGLE_API_KEY=your-key-here
```

### 3. Add medical PDFs and build the vector store
Drop one or more medical PDFs into `backend/books/`, then:
```bash
cd backend
python ingest.py
```
This loads the PDFs, splits them into ~1000-char chunks, embeds them locally, and
saves the vectors to `backend/chroma_db/`. Re-run only when you add new PDFs.

### 4. Run the backend
```bash
cd backend
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

### 5. Load the extension
1. Open `chrome://extensions`
2. Enable **Developer mode** (top-right)
3. **Load unpacked** → select the `extension/` folder
4. Click the 🩺 icon and ask a question

## Notes
- The medical PDFs are **not** included in this repo (copyrighted + large). Supply
  your own — e.g. Harrison's Principles of Internal Medicine, the Merck Manual, or
  WHO clinical guidelines.
- Embeddings run **locally**, so there's no per-request API cost or rate limit for
  the vector search — only the final answer call goes to Gemini.

## Possible next steps
- Multi-turn conversation memory
- Tighten CORS to the extension's origin (currently open for local dev)
- Stream answers token-by-token
- Show a snippet of each source passage
