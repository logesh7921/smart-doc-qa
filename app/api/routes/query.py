from fastapi import APIRouter, HTTPException

from app.models.schemas import Citation, QueryRequest, QueryResponse
from app.services.llm_service import generate_answer
from app.services.vector_store import search_similar

router = APIRouter()


@router.post("/query", response_model=QueryResponse)
async def query_documents(request: QueryRequest):
    """
    Ask a question against uploaded documents.
    Returns an AI-generated answer with exact source citations.
    """
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")

    # Retrieve relevant chunks
    relevant_chunks = search_similar(
        query=request.question,
        top_k=request.top_k,
    )

    if not relevant_chunks:
        raise HTTPException(
            status_code=404,
            detail="No documents found. Please upload documents first.",
        )

    # Generate answer with citations
    answer = generate_answer(
        question=request.question,
        context_chunks=relevant_chunks,
    )

    # Build citation objects
    citations = [
        Citation(
            chunk_text=chunk["text"][:300] + "..."
            if len(chunk["text"]) > 300
            else chunk["text"],
            source_file=chunk["source_file"],
            chunk_index=chunk["chunk_index"],
            relevance_score=chunk["relevance_score"],
        )
        for chunk in relevant_chunks
    ]

    return QueryResponse(
        question=request.question,
        answer=answer,
        citations=citations,
        total_sources_used=len(citations),
    )
