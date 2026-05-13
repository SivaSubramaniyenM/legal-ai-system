import chromadb
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction
from retrieval.chunker import chunk_text
import uuid


_embedding_fn = SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
_client = chromadb.PersistentClient(path="./data/chroma_store")
_collection = _client.get_or_create_collection(
    name="legal_docs",
    embedding_function=_embedding_fn
)


def index_document(structured_doc: dict):
    text = structured_doc.get("raw_text", "")
    source = structured_doc.get("source", "unknown")

    chunks = chunk_text(text)
    if not chunks:
        return

    ids = [str(uuid.uuid4()) for _ in chunks]
    metadatas = [{"source": source, "chunk_index": i} for i in range(len(chunks))]

    _collection.add(documents=chunks, ids=ids, metadatas=metadatas)
    print(f"[vector_store] indexed {len(chunks)} chunks from '{source}'")


def query(query_text: str, n_results: int = 5) -> list[dict]:
    results = _collection.query(query_texts=[query_text], n_results=n_results)

    passages = []
    for doc, meta in zip(results["documents"][0], results["metadatas"][0]):
        passages.append({
            "text": doc,
            "source": meta.get("source"),
            "chunk_index": meta.get("chunk_index")
        })

    return passages
