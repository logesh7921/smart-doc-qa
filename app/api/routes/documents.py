import uuid

from fastapi import APIRouter, HTTPException, UploadFile

from app.core.chunker import chunk_text
from app.core.file_parser import parse_file
from app.models.schemas import DeleteResponse, UploadResponse
from app.services.vector_store import delete_document, list_documents, store_chunks

router = APIRouter()

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt", ".csv"}


@router.post("/documents/upload", response_model=UploadResponse)
async def upload_document(file: UploadFile):
    """Upload a document, parse it, chunk it, and store embeddings."""
    # Validate file type
    filename = file.filename or "unknown"
    suffix = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""

    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {suffix}. "
            f"Allowed: {', '.join(ALLOWED_EXTENSIONS)}",
        )

    # Read file content
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Empty file uploaded")

    # Parse document
    try:
        text = parse_file(file_path="", file_content=content, filename=filename)
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"Failed to parse file: {str(e)}")

    if not text.strip():
        raise HTTPException(
            status_code=422, detail="No text content could be extracted from file"
        )

    # Chunk the text
    document_id = str(uuid.uuid4())[:8]
    chunks = chunk_text(text=text, source_file=filename)

    if not chunks:
        raise HTTPException(status_code=422, detail="No chunks generated from file")

    # Store in vector DB
    total_stored = store_chunks(chunks=chunks, document_id=document_id)

    return UploadResponse(
        message="Document uploaded and processed successfully",
        filename=filename,
        total_chunks=total_stored,
        document_id=document_id,
    )


@router.get("/documents")
async def get_documents():
    """List all uploaded documents."""
    documents = list_documents()
    return {"documents": documents, "total": len(documents)}


@router.delete("/documents/{document_id}", response_model=DeleteResponse)
async def remove_document(document_id: str):
    """Delete a document and its chunks from the vector store."""
    deleted = delete_document(document_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Document not found")

    return DeleteResponse(
        message="Document deleted successfully",
        document_id=document_id,
    )
