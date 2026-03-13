"""
PDF Parser Module

Extracts text content from PDF files using pdfplumber.
"""

import pdfplumber


def extract_text_from_pdf(file_path: str) -> str:
    """
    Extract all text from a PDF file.

    Args:
        file_path: Path to the PDF file.

    Returns:
        The full text content of the PDF as a string.
    """
    text = ""
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text


def extract_text_from_pdf_bytes(file_content: bytes) -> str:
    """
    Extract text from PDF file content (bytes).

    Args:
        file_content: PDF file content as bytes.

    Returns:
        The full text content of the PDF as a string.
    """
    import io
    text = ""
    with pdfplumber.open(io.BytesIO(file_content)) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text
