import os
os.environ["HF_HUB_OFFLINE"] = "1"  # use the cached model, never call the network
from langchain_community.document_loaders import PyPDFDirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from dotenv import load_dotenv

load_dotenv()

MAX_CHUNKS = None   # None = ingest every chunk (full books)
BATCH_SIZE = 100        

PAUSE = 1               

loader = PyPDFDirectoryLoader('books')
docs = loader.load()
print(f"Loaded {len(docs)} pages")

splitter = RecursiveCharacterTextSplitter(
    chunk_size = 1000,
    chunk_overlap = 150
)
chunks = splitter.split_documents(docs)
print(f"Split into {len(chunks)} chunks")

# Only take the first MAX_CHUNKS so we don't blow the free-tier quota
chunks = chunks[:MAX_CHUNKS]
print(f"Using {len(chunks)} chunks for this run")

embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

db = Chroma(persist_directory='chroma_db', embedding_function=embeddings)

for i in range(0, len(chunks), BATCH_SIZE):
    batch = chunks[i:i + BATCH_SIZE]
    db.add_documents(batch)
    print(f"  embedded {i + len(batch)}/{len(chunks)}")

print('Done! Vectors saved to chroma_db/')
