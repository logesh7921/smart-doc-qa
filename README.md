# 📄 Smart Doc QA

> RAG pipeline with citation tracking — upload PDFs, DOCX, TXT, CSV and get AI-generated answers with exact source references.

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 🎯 Problem

Most document Q&A tools give you answers but never tell you **where** they found the information. You're left guessing which paragraph, which page, or even which file the answer came from — making it impossible to verify or trust the output.

## 💡 Solution

**Smart Doc QA** is a custom-built RAG (Retrieval-Augmented Generation) pipeline that:

- Accepts **multiple file formats** (PDF, DOCX, TXT, CSV)
- Uses **sentence-aware chunking** with configurable overlap
- Stores embeddings in **ChromaDB** for fast similarity search
- Generates answers using **Google Gemini** with **exact source citations**
- Returns which chunk from which file was used for every claim

## 🏗️ Architecture

```
                    ┌─────────────────────────────────────────────┐
                    │              Smart Doc QA                    │
                    └─────────────────────────────────────────────┘

 INGESTION FLOW:
 ┌──────┐    ┌────────────┐    ┌──────────────┐    ┌──────────┐    ┌──────────┐
 │Upload│───►│File Parser │───►│Sentence-Aware│───►│ Gemini   │───►│ChromaDB  │
 │ API  │    │PDF/DOCX/CSV│    │  Chunker     │    │Embeddings│    │  Store   │
 └──────┘    └────────────┘    └──────────────┘    └──────────┘    └──────────┘

 QUERY FLOW:
 ┌──────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────────┐
 │Query │───►│  Embed   │───►│ Retrieve │───►│ Gemini   │───►│Answer +      │
 │ API  │    │  Query   │    │ Top-K    │    │ Generate │    │Citations     │
 └──────┘    └──────────┘    └──────────┘    └──────────┘    └──────────────┘
```

## ⚡ Quick Start

### Prerequisites

- Python 3.11+
- Free [Gemini API Key](https://aistudio.google.com)

### Installation

```bash
# Clone the repo
git clone https://github.com/logesh7921/smart-doc-qa.git
cd smart-doc-qa

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Open .env and add your GEMINI_API_KEY

# Run the application
uvicorn app.main:app --reload
```

The API will be live at **http://localhost:8000** and docs at **http://localhost:8000/docs**

## 📡 API Endpoints

### Upload a Document
```bash
curl -X POST http://localhost:8000/api/v1/documents/upload \
  -F "file=@your_document.pdf"
```

### Ask a Question
```bash
curl -X POST http://localhost:8000/api/v1/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the main topic of this document?"}'
```

### List Documents
```bash
curl http://localhost:8000/api/v1/documents
```

### Delete a Document
```bash
curl -X DELETE http://localhost:8000/api/v1/documents/{document_id}
```

### Sample Response (with Citations)
```json
{
  "question": "What are the key findings?",
  "answer": "The report highlights three key findings: First, revenue grew by 15% year-over-year [Source 1]. Second, customer retention improved to 92% [Source 2]. Third, the new product line exceeded targets by 20% [Source 3].",
  "citations": [
    {
      "chunk_text": "Annual revenue showed a 15% increase compared to...",
      "source_file": "annual_report.pdf",
      "chunk_index": 3,
      "relevance_score": 0.9234
    },
    {
      "chunk_text": "Customer retention metrics improved significantly...",
      "source_file": "annual_report.pdf",
      "chunk_index": 7,
      "relevance_score": 0.8891
    }
  ],
  "total_sources_used": 3
}
```

## 📁 Project Structure

```
smart-doc-qa/
├── app/
│   ├── main.py                # FastAPI entry point
│   ├── config.py              # Pydantic settings
│   ├── api/routes/
│   │   ├── documents.py       # Upload, list, delete endpoints
│   │   └── query.py           # Question-answering endpoint
│   ├── core/
│   │   ├── file_parser.py     # PDF, DOCX, TXT, CSV parsers
│   │   └── chunker.py         # Sentence-aware chunking engine
│   ├── models/
│   │   └── schemas.py         # Pydantic request/response models
│   └── services/
│       ├── llm_service.py     # Gemini embeddings & generation
│       └── vector_store.py    # ChromaDB operations
├── tests/
│   ├── conftest.py            # Test fixtures
│   └── test_core.py           # Unit tests
├── .env.example
├── .gitignore
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## 🧪 Running Tests

```bash
pytest tests/ -v
```

## 🐳 Docker

```bash
docker-compose up --build
```

## 🔧 Configuration

All settings are configurable via `.env`:

| Variable | Default | Description |
|----------|---------|-------------|
| `GEMINI_API_KEY` | — | Your Gemini API key |
| `LLM_MODEL` | `gemini-2.0-flash` | Model for answer generation |
| `EMBEDDING_MODEL` | `text-embedding-004` | Model for embeddings |
| `CHUNK_SIZE` | `1000` | Max characters per chunk |
| `CHUNK_OVERLAP` | `200` | Overlap between chunks |
| `TOP_K` | `5` | Number of chunks to retrieve |

## 💡 Key Technical Decisions

- **Sentence-aware chunking** over fixed-size: preserves semantic boundaries, leading to better retrieval accuracy
- **ChromaDB** over FAISS: persistent storage, built-in metadata filtering, simpler API
- **Gemini embeddings** over OpenAI: free tier, same embedding used for both indexing and querying ensures consistency
- **Citation tracking**: every chunk carries metadata (file name, index, char positions) through the entire pipeline

## 🛣️ Roadmap

- [ ] Streamlit UI for non-technical users
- [ ] Hybrid search (semantic + keyword with BM25)
- [ ] Multi-turn conversation memory
- [ ] Support for images and tables within PDFs
- [ ] Deploy to Railway/Render with live demo

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

**Built by [Logesh S](https://linkedin.com/in/logesh-s-1449a4210)** — Python Developer | GenAI Engineer
