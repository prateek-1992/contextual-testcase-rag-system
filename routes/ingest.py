from fastapi import APIRouter, Depends, HTTPException, Query, File, UploadFile
from api.deps import get_pdf_service, get_prd_vector_service
from models.schemas import IngestResponse
from services.pdf_service import PDFService
from services.vector_service import VectorService
import os
import tempfile
router = APIRouter()


@router.post("/ingest")
async def ingest_pdf(
    file: UploadFile | None = None,
    vector_service: VectorService = Depends(get_prd_vector_service),
    pdf_service: PDFService = Depends(get_pdf_service),
):
    """
    Ingest a PDF file into the knowledge base.
    
    - **file**: PDF file to upload
    
    Returns:
    - Success status
    - Number of chunks created
    - Collection name
    """
    # validate file type
    if file is None:
        raise HTTPException(status_code=400, detail="No file uploaded")
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Invalid file type")
    
    try:
        # create a temporary file
        with tempfile.NamedTemporaryFile(delete=False,suffix=".pdf") as temp_file:
            contents = await file.read()
            # write contents to temporary file
            temp_file_path = temp_file.name
            with open(temp_file_path, "wb") as f:
                f.write(contents)
            # extract and chunk text from pdf
        chunks = pdf_service.extract_and_chunk(temp_file_path)
        # ingest chunks into vector store
        results = vector_service.ingest(chunks)
        # delete temporary file
        os.unlink(temp_file_path)
        return IngestResponse(
            success=True,
            message="File ingested successfully",
            chunks_created=results["chunks_created"],
            collection_name=results["collection_name"]
        )

    except Exception as e:
        # Clean up temp file if it exists
        if temp_file_path:
            try:
                os.unlink(temp_file_path)
            except Exception as e:
                print(f"Error deleting temporary file: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
