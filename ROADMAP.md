# Medical AI Chatbot — Build Roadmap

A Chrome extension + Python (FastAPI) backend that answers medical questions
using Gemini, grounded in your own medical PDFs via RAG (LangChain + ChromaDB).

## Architecture
    Chrome Extension (popup chat)  --HTTP-->  FastAPI backend
                                                  |
                                                  +--> LangChain RAG chain
                                                          |
                                                          +--> ChromaDB (vectors)
                                                          +--> Gemini (LLM)

## Phases
- [x] 1. Setup        — folders, dependencies, Gemini API key
- [x] 2. Talk to Gemini — tiny LangChain script that chats with Gemini
- [x] 3. FastAPI backend — /chat endpoint the extension can call
- [x] 4. The extension  — Manifest V3 popup chat UI in the browser
- [x] 5. RAG ingestion  — load medical PDFs into ChromaDB
- [x] 6. RAG retrieval  — answers grounded in your books, with sources
- [x] 7. Polish         — medical safety, disclaimers, error handling
       (CORS intentionally left open `*` — local learning project)

## Important
This is an educational project. The chatbot must NOT be used as a substitute
for professional medical advice. We add disclaimers + safety prompts in Phase 7.
