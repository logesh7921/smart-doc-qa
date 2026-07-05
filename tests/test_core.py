import pytest

from app.core.chunker import Chunk, chunk_text
from app.core.file_parser import _parse_csv, _parse_txt


class TestChunker:
    """Tests for the text chunking engine."""

    def test_chunk_basic_text(self):
        text = "First sentence. Second sentence. Third sentence."
        chunks = chunk_text(text, source_file="test.txt", chunk_size=50, chunk_overlap=10)
        assert len(chunks) > 0
        assert all(isinstance(c, Chunk) for c in chunks)

    def test_chunk_preserves_source_file(self):
        text = "Some content here. More content follows."
        chunks = chunk_text(text, source_file="report.pdf")
        for chunk in chunks:
            assert chunk.source_file == "report.pdf"

    def test_chunk_indexes_are_sequential(self):
        text = "Sentence one. Sentence two. Sentence three. Sentence four. Sentence five."
        chunks = chunk_text(text, source_file="test.txt", chunk_size=30, chunk_overlap=5)
        for i, chunk in enumerate(chunks):
            assert chunk.index == i

    def test_empty_text_returns_no_chunks(self):
        chunks = chunk_text("", source_file="empty.txt")
        assert chunks == []

    def test_whitespace_only_returns_no_chunks(self):
        chunks = chunk_text("   \n\n  ", source_file="blank.txt")
        assert chunks == []

    def test_single_sentence_returns_one_chunk(self):
        text = "This is a single sentence without any period ending"
        chunks = chunk_text(text, source_file="test.txt", chunk_size=1000)
        assert len(chunks) == 1


class TestFileParser:
    """Tests for file parsing utilities."""

    def test_parse_txt(self):
        content = b"Hello world. This is a test."
        result = _parse_txt(content)
        assert "Hello world" in result
        assert "This is a test" in result

    def test_parse_csv(self):
        content = b"name,age\nAlice,30\nBob,25"
        result = _parse_csv(content)
        assert "name" in result
        assert "Alice" in result
        assert "Bob" in result

    def test_parse_empty_csv(self):
        content = b""
        result = _parse_csv(content)
        assert result == ""

    def test_parse_txt_handles_encoding(self):
        content = "Unicode: café résumé".encode("utf-8")
        result = _parse_txt(content)
        assert "café" in result


class TestHealthEndpoint:
    """Tests for the API health check."""

    def test_health_check(self, client):
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["app"] == "smart-doc-qa"

    def test_docs_endpoint(self, client):
        response = client.get("/docs")
        assert response.status_code == 200
