"""Retrieve top-k relevant policy chunks from ChromaDB."""

import chromadb
from sentence_transformers import SentenceTransformer

from src.config import CHROMA_DIR, COLLECTION_NAME, EMBED_MODEL, MAX_DISTANCE, TOP_K

_model: SentenceTransformer | None = None
_collection = None


def _get_resources():
    global _model, _collection
    if _model is None:
        _model = SentenceTransformer(EMBED_MODEL)
    if _collection is None:
        client = chromadb.PersistentClient(path=CHROMA_DIR)
        _collection = client.get_collection(name=COLLECTION_NAME)
    return _model, _collection


def retrieve(question: str, k: int = TOP_K) -> dict:
    """Embed question, query ChromaDB for top k chunks, and check relevance threshold."""
    model, collection = _get_resources()
    query_embedding = model.encode([question]).tolist()
    results = collection.query(
        query_embeddings=query_embedding,
        n_results=k,
        include=["documents", "metadatas", "distances"],
    )

    docs = results.get("documents", [[]])[0]
    metas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    chunks = []
    for doc, meta, dist in zip(docs, metas, distances):
        chunks.append(
            {
                "text": doc,
                "page": meta.get("page"),
                "section": meta.get("section", "N/A"),
                "distance": float(dist),
            }
        )

    relevant = bool(chunks) and chunks[0]["distance"] <= MAX_DISTANCE
    return {"chunks": chunks, "relevant": relevant}
