from fastapi import APIRouter, Depends, HTTPException, Query, File, UploadFile

from api.deps import get_llm_service, get_pdf_service, get_prd_vector_service
from models.schemas import GenerateResponse
from services.llm_service import LLMService
from services.pdf_service import PDFService
from services.vector_service import VectorService
import tempfile
import os

router = APIRouter()

@router.post("/generate", response_model=GenerateResponse)
async def generate_test_case(
    query: str = Query(..., min_length=5, description="The query to generate a test case for"),
    fileUpload: UploadFile | None = File(None, description="The PRD file to generate a test case for"),
    include_context: bool = Query(False, description="Include full context in response (increases payload size)"),
    pdf_service: PDFService = Depends(get_pdf_service),
    llm_service: LLMService = Depends(get_llm_service),
    prd_vector_service: VectorService = Depends(get_prd_vector_service),
):
    """
    Generate a test case for a given query.
    - **query**: The query to generate a test case for
    - **fileUpload**: The PRD file to generate a test case for
    - **llm_service**: The LLM service to use
    - **prd_vector_service**: The PRD vector service to use
    """
    temp_file_path = None
    try:
        """
        1. upload the file, generate embedding for it
        2. search the vector store for similar documents
        3. generate test cases
        """
        new_prd_content = ""
        prd_filename = "no_file_uploaded.pdf"
        
        if fileUpload:
            # create a temporary file
            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
                contents = await fileUpload.read()
                # write contents to temporary file
                temp_file_path = temp_file.name
                with open(temp_file_path, "wb") as f:
                    f.write(contents)
                # extract and chunk text from pdf
                chunks = pdf_service.extract_and_chunk(temp_file_path)

                # new prd content - join chunks with double newline for better readability
                new_prd_content = "\n\n".join(chunks)
                prd_filename = fileUpload.filename or "uploaded_prd.pdf"

        # Search the knowledge base using user's query
        context_retrieved_for_user_query = prd_vector_service.search(query, k=5)

        # Prepare context from retrieved results
        context_chunks = []
        context_summary = {
            "count": len(context_retrieved_for_user_query),
            "topics": []
        }
        
        for result in context_retrieved_for_user_query:
            context_chunks.append(result["content"])
            # Extract first 100 chars as topic preview
            preview = result["content"][:100].replace("\n", " ").strip()
            context_summary["topics"].append(preview + "..." if len(result["content"]) > 100 else preview)
        
        # Join context chunks with separator for better readability
        context_chunks_str = "\n\n---\n\n".join(context_chunks)

        # Generate test cases using LLM
        test_cases = llm_service.generate_test_cases(new_prd_content, context_chunks_str, query)
        
        # Build response - only include full context if requested
        response_data = {
            "test_cases": test_cases,
            "context_used": context_chunks if include_context else None,
            "context_summary": context_summary if not include_context else None,
            "prd_filename": prd_filename
        }
        
        return GenerateResponse(**response_data)
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        # Clean up temporary file if it was created
        if temp_file_path and os.path.exists(temp_file_path):
            try:
                os.unlink(temp_file_path)
            except OSError:
                pass  # Ignore errors during cleanup

