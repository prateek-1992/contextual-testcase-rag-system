from fastapi import APIRouter, Depends, HTTPException, Query
from api.deps import get_prd_vector_service
from models.schemas import SearchResponse, SearchResult
from typing import Literal

from services.vector_service import VectorService

router = APIRouter()


@router.get("/search/knowledge-base", response_model=SearchResponse)
async def search_knowledge_base(
    query: str = Query(..., min_length=1, description="The query to search for"),
    collection: Literal["test_cases", "prd_docs"] = Query(
        default="test_cases", description="The collection to search in"
    ),
    k: int = Query(
        default=5, ge=1, le=20, description="The number of results to return"
    ),
    prd_vector_service: VectorService = Depends(get_prd_vector_service),
):
    """
    Search the knowledge base for similar documents.
    - **query**: Search text
    - **collection**: Which collection to search (test_cases or prd_docs)
    - **k**: Number of results to return (1-20)
    """
    try:
        service = prd_vector_service
        raw_results = service.search(query, k)
        results = [SearchResult(content=result["content"], score=result["score"], metadata=result["metadata"]) for result in raw_results]
        return SearchResponse(
            query=query,
            results=results,
            total=len(results)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
   

