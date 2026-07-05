import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    """Create a test client for the FastAPI app."""
    return TestClient(app)


@pytest.fixture
def sample_txt_content():
    """Sample text content for testing."""
    return b"""Artificial Intelligence is transforming industries worldwide.
Machine learning models can now process natural language with high accuracy.
RAG systems combine retrieval with generation for better factual answers.
Vector databases like ChromaDB enable fast similarity search over embeddings.
FastAPI provides high-performance async web APIs for Python applications."""


@pytest.fixture
def sample_csv_content():
    """Sample CSV content for testing."""
    return b"""name,role,department
Alice,Engineer,AI Team
Bob,Manager,Backend Team
Charlie,Designer,Frontend Team"""
