from pydantic import BaseModel


class UploadResponse(BaseModel):
    message: str
    filename: str
    total_chunks: int
    document_id: str


class Citation(BaseModel):
    chunk_text: str
    source_file: str
    chunk_index: int
    relevance_score: float


class QueryRequest(BaseModel):
    question: str
    top_k: int = 5


class QueryResponse(BaseModel):
    question: str
    answer: str
    citations: list[Citation]
    total_sources_used: int


class DeleteResponse(BaseModel):
    message: str
    document_id: str
