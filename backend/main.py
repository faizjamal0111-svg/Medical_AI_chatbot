import os
os.environ["HF_HUB_OFFLINE"] = "1"  # use the cached model, never call the network
from fastapi import FastAPI
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

load_dotenv()

llm = ChatGoogleGenerativeAI(
    model = 'gemini-flash-latest',
    temperature = 0.4,
    timeout = 30,        # give up on a single call after 30s
    max_retries = 2      # retry a couple of times on transient errors
)

embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
db = Chroma(persist_directory="chroma_db", embedding_function=embeddings)

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

class Chatrequest(BaseModel):
    message : str


@app.get("/")
def health():
    return {"status": "ok"}


PROMPT = """You are a careful medical assistant. Answer the question using ONLY the
context below, which comes from trusted medical textbooks. If the context does not
contain the answer, say you don't have enough information rather than guessing.

Context:
{context}

Question: {question}

Answer:"""


@app.post("/chat")
def chat(request: Chatrequest):
    # Guard against empty / whitespace-only questions
    question = request.message.strip()
    if not question:
        return {"reply": "Please type a question.", "sources": []}

    try:
        # Step 2 — retrieve the most relevant chunks from the vector DB
        docs = db.similarity_search(question, k=4)
        context = "\n\n".join(d.page_content for d in docs)

        # Step 3 — build the grounded prompt
        prompt = PROMPT.format(context=context, question=question)

        # Step 4 — ask Gemini using the grounded prompt
        response = llm.invoke(prompt)

        # Collect the unique book + page each chunk came from
        sources = []
        for d in docs:
            name = os.path.basename(d.metadata.get("source", "unknown"))
            page = d.metadata.get("page")
            label = f"{name} (p. {page + 1})" if page is not None else name
            if label not in sources:
                sources.append(label)

        return {"reply": response.text, "sources": sources}

    except Exception as e:
        # Log the real error to the server console for debugging...
        print(f"[chat error] {type(e).__name__}: {e}")
        # ...but show the user a friendly message instead of a 500 crash
        return {
            "reply": "⚠️ Sorry, I couldn't get an answer right now "
                     "(the AI service may be busy). Please try again in a moment.",
            "sources": [],
        }