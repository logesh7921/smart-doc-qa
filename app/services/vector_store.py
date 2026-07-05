import chromadb

from app.config import settings
from app.core.chunker import Chunk
from app.services.llm_service import get_embeddings, get_query_embedding

# Initialize ChromaDB with persistent storage
client = chromadb.PersistentClient(path=settings.CHROMA_PERSIST_DIR)


def get_or_create_collection() -> chromadb.Collection:
    """Get or create the document collection."""
    return client.get_or_create_collection(
        name=settings.COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )


def store_chunks(chunks: list[Chunk], document_id: str) -> int:
    """Store document chunks with embeddings in ChromaDB."""
    collection = get_or_create_collection()

    texts = [chunk.text for chunk in chunks]
    embeddings = get_embeddings(texts)

    ids = [f"{document_id}_chunk_{chunk.index}" for chunk in chunks]
    metadatas = [
        {
            "source_file": chunk.source_file,
            "chunk_index": chunk.index,
            "start_char": chunk.start_char,
            "end_char": chunk.end_char,
            "document_id": document_id,
        }
        for chunk in chunks
    ]

    collection.add(
        ids=ids,
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas,
    )

    return len(chunks)


def search_similar(query: str, top_k: int = None) -> list[dict]:
    """Search for similar chunks using query embedding."""
    top_k = top_k or settings.TOP_K
    collection = get_or_create_collection()

    # Check if collection has documents
    if collection.count() == 0:
        return []

    query_embedding = get_query_embedding(query)

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, collection.count()),
        include=["documents", "metadatas", "distances"],
    )

    chunks = []
    for i in range(len(results["ids"][0])):
        chunks.append(
            {
                "text": results["documents"][0][i],
                "source_file": results["metadatas"][0][i]["source_file"],
                "chunk_index": results["metadatas"][0][i]["chunk_index"],
                "document_id": results["metadatas"][0][i]["document_id"],
                "relevance_score": round(1 - results["distances"][0][i], 4),
            }
        )

    return chunks


def delete_document(document_id: str) -> bool:
    """Delete all chunks belonging to a document."""
    collection = get_or_create_collection()

    # Get all IDs for this document
    results = collection.get(
        where={"document_id": document_id},
        include=[],
    )

    if results["ids"]:
        collection.delete(ids=results["ids"])
        return True
    return False


def list_documents() -> list[dict]:
    """List all unique documents in the store."""
    collection = get_or_create_collection()

    if collection.count() == 0:
        return []

    all_data = collection.get(include=["metadatas"])

    # Deduplicate by document_id
    seen = {}
    for meta in all_data["metadatas"]:
        doc_id = meta["document_id"]
        if doc_id not in seen:
            seen[doc_id] = {
                "document_id": doc_id,
                "source_file": meta["source_file"],
                "chunk_count": 0,
            }
        seen[doc_id]["chunk_count"] += 1

    return list(seen.values())
