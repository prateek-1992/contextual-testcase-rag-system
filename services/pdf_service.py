from langchain_community.document_loaders.pdf import PyPDFLoader
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
import os
class PDFService:
    def __init__(self,chunk_size:int, chunk_overlap:int):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.text_splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)

    def extract_text(self, pdf_path: str) -> list[Document]:
        """
        Extract text from a PDF file.

        Args:
            pdf_path: Path to the PDF file to extract text from.
            
        Returns:
            A list of Document objects, one for each page in the PDF.
            Each Document contains page_content and metadata (including page number).
        Raises:
            FileNotFoundError: If the PDF file does not exist.
        """
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
        loader = PyPDFLoader(pdf_path)
        pages = loader.load()
        return pages
    
    def extract_and_chunk(self, pdf_path: str) -> list[str]:
        """
        Extract text from a PDF file and chunk it into smaller pieces.

        Args:
            pdf_path: Path to the PDF file to extract text from.
            
        Returns:
            A list of strings, each containing a chunk of text from the PDF.
        """
        text = self.extract_text(pdf_path)
        chunks = self.text_splitter.split_documents(text)
        return [chunk.page_content for chunk in chunks]
