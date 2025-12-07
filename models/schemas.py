from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any


class SearchResult(BaseModel):
    """
    Response schema for a search result.
    """
    content: str = Field(description="The content of the search result")
    score: float = Field(description="The score of the search result")
    metadata: Dict[str, Any] = Field(description="The metadata of the search result")


class SearchRequest(BaseModel):
    """
    Request schema for searching the vector store.
    """
    query: str = Field(description="The query to search for")
    k: int = Field(description="The number of results to return")



class SearchResponse(BaseModel):
    """
    Response schema for a search response.
    """
    query: str = Field(description="The query that was used for the search")
    results: List[SearchResult] = Field(description="The list of search results")
    total:int = Field(description="The total number of results")


class IngestResponse(BaseModel):
    """
    Response schema for a ingest response.
    """
    success: bool = Field(description="Whether the ingest was successful")
    message: str = Field(description="The message from the ingest")
    chunks_created: int = Field(description="The number of chunks created")
    collection_name: str = Field(description="The name of the collection that was used for the ingest")


class GenerateRequest(BaseModel):
    """Request to generate test cases"""
    user_prompt: Optional[str] = Field(
        default=None, 
        description="Additional instructions for test case generation"
    )

class GenerateResponse(BaseModel):
    """
    Response schema for a generate response.
    """
    test_cases: str = Field(description="The generated test cases")
    context_used: Optional[List[str]] = Field(
        default=None, 
        description="The retrieved chunks used (only included if include_context=true)"
    )
    context_summary: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Summary of context used (count, topics) - lightweight alternative"
    )
    prd_filename: str = Field(description="The filename of the PRD that was used for the generation")


# Health check
class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    services: Dict[str, bool]