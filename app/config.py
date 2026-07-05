from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "smart-doc-qa"
    DEBUG: bool = True

    # Gemini
    GEMINI_API_KEY: str = ""
    LLM_MODEL: str = "gemini-2.0-flash"
    EMBEDDING_MODEL: str = "text-embedding-004"

    # ChromaDB
    CHROMA_PERSIST_DIR: str = "./chroma_db"
    COLLECTION_NAME: str = "documents"

    # Chunking
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 200

    # Retrieval
    TOP_K: int = 5

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
