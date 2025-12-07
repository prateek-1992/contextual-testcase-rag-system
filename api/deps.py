from services.vector_service import VectorService
from services.llm_service import LLMService
from services.pdf_service import PDFService
from functools import lru_cache
import os

# @lru_cache
# def get_test_cases_vector_service() -> VectorService:
#     """Get the vector service"""
#     if not os.getenv("QDRANT_URL"):
#         raise ValueError("QDRANT_URL is not set")
#     if not os.getenv("TEST_CASES_COLLECTION_NAME"):
#         raise ValueError("QDRANT_COLLECTION_NAME is not set")
#     return VectorService(url=str(os.getenv("QDRANT_URL")), collection_name=str(os.getenv("TEST_CASES_COLLECTION_NAME")))


@lru_cache
def get_prd_vector_service() -> VectorService:
    """Get the vector service"""
    if not os.getenv("QDRANT_URL"):
        raise ValueError("QDRANT_URL is not set")
    if not os.getenv("PRD_COLLECTION_NAME"):
        raise ValueError("PRD_COLLECTION_NAME is not set")
    return VectorService(url=str(os.getenv("QDRANT_URL")), collection_name=str(os.getenv("PRD_COLLECTION_NAME")))

@lru_cache
def get_llm_service() -> LLMService:
    """Get the LLM service"""
    if not os.getenv("LLM_MODEL_NAME"):
        raise ValueError("LLM_MODEL_NAME is not set")
    return LLMService(model_name=str(os.getenv("LLM_MODEL_NAME")))

@lru_cache
def get_pdf_service() -> PDFService:
    """Get the PDF service"""
    if not os.getenv("PDF_CHUNK_SIZE"):
        raise ValueError("PDF_CHUNK_SIZE is not set")
    if not os.getenv("PDF_CHUNK_OVERLAP"):
        raise ValueError("PDF_CHUNK_OVERLAP is not set")
    return PDFService(chunk_size=int(str(os.getenv("PDF_CHUNK_SIZE"))), chunk_overlap=int(str(os.getenv("PDF_CHUNK_OVERLAP"))))