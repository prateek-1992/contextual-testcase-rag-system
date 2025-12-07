# QA Test Case Generator

> AI-powered test case generation using RAG (Retrieval Augmented Generation) and Large Language Models

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.124+-green.svg)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 🎯 Overview

QA Test Case Generator is an intelligent API that automatically generates comprehensive test cases from Product Requirements Documents (PRDs) using Retrieval Augmented Generation (RAG). It leverages vector embeddings, semantic search, and LLMs to create high-quality, actionable test cases based on your existing knowledge base.

### Key Features

- 📄 **PDF Processing**: Extract and chunk text from PRD documents
- 🔍 **Semantic Search**: Find relevant context from your knowledge base using vector similarity
- 🤖 **AI-Powered Generation**: Generate test cases using Google Gemini LLM
- 📊 **Visualization**: Beautiful HTML reports of generated test cases
- 🚀 **RESTful API**: Easy-to-use FastAPI endpoints
- 💾 **Vector Storage**: Persistent knowledge base using Qdrant
- ⚡ **Optimized Responses**: Optional lightweight context summaries to reduce payload size

## 🏗️ Architecture

```
┌─────────────┐
│   FastAPI   │  ← REST API Layer
└──────┬──────┘
       │
       ├─── Ingest: Upload PRDs → Extract → Chunk → Embed → Store
       ├─── Search: Query → Vector Search → Retrieve Context
       └─── Generate: Query + PRD → RAG → LLM → Test Cases
              │
              ├─── Qdrant (Vector DB)
              ├─── Google Gemini (LLM)
              └─── LangChain (Orchestration)
```

## 📋 Prerequisites

- Python 3.11 or higher
- [uv](https://github.com/astral-sh/uv) package manager (recommended) or pip
- Docker and Docker Compose (for Qdrant)
- Google Gemini API key

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/qa-assistant.git
cd qa-assistant
```

### 2. Install Dependencies

Using `uv` (recommended):
```bash
uv sync
```

Or using `pip`:
```bash
pip install -e .
```

### 3. Set Up Environment Variables

Create a `.env` file in the root directory:

```env
# Qdrant Configuration
QDRANT_URL=http://localhost:6333
PRD_COLLECTION_NAME=prd-docs

# LLM Configuration
LLM_MODEL_NAME=gemini-1.5-pro
GEMINI_API_KEY=your_gemini_api_key_here

# Embedding Configuration
EMBEDDING_MODEL_NAME=text-embedding-004
# OR
GEMINI_EMBEDDING_MODEL_NAME=text-embedding-004

# PDF Processing Configuration
PDF_CHUNK_SIZE=1000
PDF_CHUNK_OVERLAP=200
```

### 4. Start Qdrant Vector Database

```bash
docker-compose up -d
```

This starts Qdrant on `http://localhost:6333`

### 5. Run the Application

```bash
python main.py
```

Or using `uvicorn` directly:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

### 6. Access API Documentation

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## 📚 API Endpoints

### 1. Ingest PRD Documents

Upload a PDF PRD to build your knowledge base.

```bash
POST /api/ingest
Content-Type: multipart/form-data

file: <PDF file>
```

**Response:**
```json
{
  "success": true,
  "message": "File ingested successfully",
  "chunks_created": 42,
  "collection_name": "prd-docs"
}
```

### 2. Generate Test Cases

Generate test cases from a query, optionally with a new PRD.

```bash
POST /api/generate?query=login%20test%20case&include_context=false

# Optional: Upload a new PRD
fileUpload: <PDF file>
```

**Query Parameters:**
- `query` (required): Description of test cases to generate (min 5 characters)
- `fileUpload` (optional): New PRD file to generate test cases for
- `include_context` (optional, default: false): Include full context in response

**Response:**
```json
{
  "test_cases": "---\nTest Case ID: TC-001\n...",
  "context_summary": {
    "count": 5,
    "topics": ["Email address (required...", "..."]
  },
  "prd_filename": "product-requirements.pdf"
}
```

**Example:**
```bash
# Generate 1 login test case
curl "http://localhost:8000/api/generate?query=give%20me%20only%201%20login%20test%20case"

# Generate test cases with a new PRD
curl -X POST "http://localhost:8000/api/generate?query=checkout%20flow" \
  -F "fileUpload=@new-prd.pdf"
```

### 3. Search Knowledge Base

Search your knowledge base for similar documents.

```bash
GET /api/search/knowledge-base?query=login&k=5&collection=prd_docs
```

**Query Parameters:**
- `query` (required): Search text
- `collection` (optional, default: "test_cases"): Collection to search (`prd_docs` or `test_cases`)
- `k` (optional, default: 5): Number of results (1-20)

**Response:**
```json
{
  "query": "login",
  "results": [
    {
      "content": "...",
      "score": 0.95,
      "metadata": {}
    }
  ],
  "total": 5
}
```

### 4. Health Check

```bash
GET /health
```

## 🎨 Visualization

Generate beautiful HTML visualizations of your test cases:

```bash
# From API response JSON file
python scripts/visualize_test_cases.py response.json output.html

# From stdin
echo '{"test_cases": "..."}' | python scripts/visualize_test_cases.py
```

The visualization includes:
- 📊 Statistics dashboard
- 📋 Formatted test cases with color-coded priorities
- 📚 Knowledge base context references
- 🎯 Interactive, responsive design

## 🔧 Configuration

### Environment Variables

| Variable | Description | Required | Default |
|----------|-------------|----------|---------|
| `QDRANT_URL` | Qdrant server URL | Yes | - |
| `PRD_COLLECTION_NAME` | Vector collection name | Yes | - |
| `LLM_MODEL_NAME` | Gemini model name | Yes | - |
| `GEMINI_API_KEY` | Google Gemini API key | Yes | - |
| `EMBEDDING_MODEL_NAME` | Embedding model name | Yes* | - |
| `GEMINI_EMBEDDING_MODEL_NAME` | Alternative embedding model | Yes* | - |
| `PDF_CHUNK_SIZE` | Text chunk size | Yes | - |
| `PDF_CHUNK_OVERLAP` | Chunk overlap size | Yes | - |

*Either `EMBEDDING_MODEL_NAME` or `GEMINI_EMBEDDING_MODEL_NAME` is required.

### PDF Chunking

Adjust chunk size and overlap based on your PRD structure:
- **Small chunks (500-800)**: Better for specific requirements
- **Large chunks (1000-1500)**: Better for context preservation
- **Overlap (10-20% of chunk size)**: Prevents information loss at boundaries

## 🏛️ Project Structure

```
qa-assistant/
├── api/
│   └── deps.py              # Dependency injection
├── models/
│   └── schemas.py           # Pydantic models
├── routes/
│   ├── generate.py          # Test case generation endpoint
│   ├── ingest.py            # PRD ingestion endpoint
│   └── search.py            # Knowledge base search
├── services/
│   ├── llm_service.py       # LLM integration (Gemini)
│   ├── pdf_service.py      # PDF processing
│   └── vector_service.py    # Vector store operations
├── scripts/
│   └── visualize_test_cases.py  # HTML visualization
├── main.py                  # FastAPI application
├── docker-compose.yml       # Qdrant setup
├── pyproject.toml          # Project configuration
└── README.md               # This file
```

## 🧪 How It Works

### 1. Knowledge Base Setup

1. Upload PRD documents via `/api/ingest`
2. PDFs are extracted and chunked into manageable pieces
3. Chunks are embedded using Google's embedding models
4. Embeddings are stored in Qdrant vector database

### 2. Test Case Generation

1. User provides a query (e.g., "login test case")
2. System searches knowledge base for similar content
3. Relevant context is retrieved using semantic search
4. LLM generates test cases using:
   - User's query
   - Retrieved context from knowledge base
   - Optional: New PRD content (if uploaded)

### 3. RAG Pipeline

```
User Query → Vector Search → Retrieve Top-K Documents
     ↓
Combine: Query + Context + PRD → LLM Prompt
     ↓
Generate Test Cases → Format & Return
```

## 🎯 Use Cases

- **QA Teams**: Automatically generate test cases from PRDs
- **Product Teams**: Validate requirements coverage
- **Developers**: Create test cases during development
- **Documentation**: Generate test documentation from specifications

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [FastAPI](https://fastapi.tiangolo.com/) - Modern web framework
- [LangChain](https://www.langchain.com/) - LLM orchestration
- [Qdrant](https://qdrant.tech/) - Vector database
- [Google Gemini](https://deepmind.google/technologies/gemini/) - Large Language Model

## 📧 Support

For issues, questions, or contributions, please open an issue on GitHub.

## 🔮 Roadmap

- [ ] Support for multiple LLM providers (OpenAI, Anthropic, etc.)
- [ ] Test case export formats (JIRA, TestRail, etc.)
- [ ] Multi-language support
- [ ] Test case templates and customization
- [ ] Batch processing for multiple PRDs
- [ ] Integration with CI/CD pipelines

---

Made with ❤️ for the QA community

