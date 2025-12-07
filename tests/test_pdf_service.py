import pytest
from services.pdf_service import PDFService


def test_extract_text_with_valid_pdf():
    """
        Test that extract_text() can extract text from a valid PDF.
        
        tmp_path is a pytest built-in fixture that gives us a temporary directory.
        We'll create a minimal PDF file for testing.
    """
    # Arrange: Create PDFService instance
    pdf_service = PDFService(chunk_size=100, chunk_overlap=10)

    # Create a minimal valid PDF file
    pdf_file = "tests/test_data/test.pdf"

    # extract text
    try:
        result = pdf_service.extract_text(str(pdf_file))
        
        # Assert: Should return a list of Document objects
        assert isinstance(result, list)
        # Each item should be a Document
        if result:
            assert hasattr(result[0], 'page_content')
    except Exception as e:
        pytest.fail(f"Unexpected error: {e}")


def test_extract_text_file_not_found():
    """
    Test that extract_text() raises a FileNotFoundError if the PDF file does not exist.
    """
    pdf_service = PDFService(chunk_size=100, chunk_overlap=10)
    fake_pdf_path = "tests/data/not_found.pdf"
    with pytest.raises(FileNotFoundError) as exc_info:
        pdf_service.extract_text(fake_pdf_path)
    assert fake_pdf_path in str(exc_info.value)
