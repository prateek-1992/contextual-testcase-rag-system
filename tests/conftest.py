import pytest
from fastapi.testclient import TestClient
from unittest.mock import MagicMock, Mock
from main import app


@pytest.fixture
def client():
    """
    Get the test client for the app.

    Usage in test:
    def test_something(client):
        response = client.get("/health")
        assert response.status_code == 200
    """
    return TestClient(app)


@pytest.fixture
def env_vars(monkeypatch):
    """
    Set up environment variables for testing.

    monkeypatch is a pytest fixture that allows you to temporarily
    modify environment variables, functions, etc. during tests.

    This ensures your services don't fail due to missing env vars.

    Usage: Tests automatically get this - no need to call it explicitly
    """
    monkeypatch.setenv("QDRANT_URL", "http://localhost:6333")
    monkeypatch.setenv("PRD_COLLECTION_NAME", "prd_docs")
    monkeypatch.setenv("LLM_MODEL_NAME", "gemini-2.0-flash")


@pytest.fixture
def mock_llm_service():
    """
    Mock the LLM service.
    """
    mock = Mock()
    mock.generate_test_cases.return_value = """---
        Test Case ID: TC-001
        Title: Test Login Functionality
        Preconditions: User account exists
        Steps:
        1. Navigate to login page
        2. Enter credentials
        Expected Result: User is logged in successfully
        Priority: High
        Type: Functional
---"""

    return mock


@pytest.fixture
def mock_vector_service():
    """
    Create a mock vector service.

    This mocks the Qdrant vector database operations so tests
    dont need a real database running

    Usage:
    def test_something(mock_vector_service):
        result = mock_vector_service.search("User account exists", k=5)
    """
    mock = Mock()
    mock.search.return_value = [
        {
            "content": "Sample context from knowledge base about login",
            "score": 0.95,
            "metadata": {},
        },
        {"content": "Another relevant context chunk", "score": 0.87, "metadata": {}},
    ]

    # Configure ingest() return value
    mock.ingest.return_value = {
        "success": True,
        "message": "Texts ingested successfully",
        "chunks_created": 5,
        "collection_name": "prd_docs",
    }
    return mock


@pytest.fixture
def mock_pdf_service():
    """
    Create a mock PDF service.
    """
    mock = Mock()
    # Configure extract_and_chunk() return value
    mock.extract_and_chunk.return_value = [
        "Chunk 1: Product requirements for login feature",
        "Chunk 2: User stories and acceptance criteria",
        "Chunk 3: Technical specifications",
    ]
    return mock


@pytest.fixture
def sample_pdf_content():
    """
    Sample PDF file content as bytes.

    This is a minimal valid PDF structure that can be used
    for testing file upload endpoints.

    Usage in test:
        def test_upload(sample_pdf_content):
            files = {"file": ("test.pdf", sample_pdf_content, "application/pdf")}
            response = client.post("/api/ingest", files=files)
    """
    # Minimal valid PDF structure
    return b"%PDF-1.4\n1 0 obj\n<<\n/Type /Catalog\n>>\nendobj\nxref\n0 0\ntrailer\n<<\n/Root 1 0 R\n>>\n%%EOF"


@pytest.fixture
def sample_test_case_response():
    """
    Sample test case response structure.

    Useful for testing response parsing or validation.
    """
    return {
        "test_cases": """---
            Test Case ID: TC-001
            Title: User Login
            Preconditions: User account exists
            Steps:
            1. Navigate to login page
            2. Enter username and password
            Expected Result: User is logged in
            Priority: High
            Type: Functional
            ---""",
                    "context_summary": {
                        "count": 2,
                        "topics": [
                            "Login requirements from PRD...",
                            "Authentication flow specifications...",
                        ],
                    },
                    "prd_filename": "test-prd.pdf",
    }
