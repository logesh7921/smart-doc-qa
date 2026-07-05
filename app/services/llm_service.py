import google.generativeai as genai

from app.config import settings

# Configure Gemini
genai.configure(api_key=settings.GEMINI_API_KEY)


def get_embeddings(texts: list[str]) -> list[list[float]]:
    """Generate embeddings for a list of texts using Gemini."""
    embeddings = []
    # Gemini embedding API supports batch, but we process in chunks of 100
    batch_size = 100

    for i in range(0, len(texts), batch_size):
        batch = texts[i : i + batch_size]
        result = genai.embed_content(
            model=f"models/{settings.EMBEDDING_MODEL}",
            content=batch,
            task_type="retrieval_document",
        )
        embeddings.extend(result["embedding"])

    return embeddings


def get_query_embedding(query: str) -> list[float]:
    """Generate embedding for a single query."""
    result = genai.embed_content(
        model=f"models/{settings.EMBEDDING_MODEL}",
        content=query,
        task_type="retrieval_query",
    )
    return result["embedding"]


def generate_answer(question: str, context_chunks: list[dict]) -> str:
    """Generate an answer using Gemini with retrieved context."""
    # Build context with source markers
    context_parts = []
    for i, chunk in enumerate(context_chunks):
        context_parts.append(
            f"[Source {i + 1} | File: {chunk['source_file']} | "
            f"Chunk {chunk['chunk_index']}]\n{chunk['text']}"
        )

    context = "\n\n---\n\n".join(context_parts)

    prompt = f"""You are a precise document QA assistant. Answer the question 
based ONLY on the provided context. Follow these rules strictly:

1. Only use information from the context below
2. For every claim in your answer, cite the source using [Source N] format
3. If the context doesn't contain enough information, say so clearly
4. Be concise but thorough

CONTEXT:
{context}

QUESTION: {question}

ANSWER (with [Source N] citations):"""

    model = genai.GenerativeModel(settings.LLM_MODEL)
    response = model.generate_content(prompt)

    return response.text
