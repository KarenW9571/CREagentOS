"""
PDF text extraction helpers for the Leasing Agent.
Handles both file paths (for scripts/tests) and Streamlit UploadedFile objects (for the UI).
"""

import io
from typing import Union

import PyPDF2


def extract_text(pdf_path: str) -> str:
    """
    Extract all text from a PDF file at the given path.
    Returns a single string with all pages joined by newlines.
    Raises ValueError if the file cannot be read or contains no extractable text.
    """
    try:
        with open(pdf_path, "rb") as f:
            return _parse_reader(PyPDF2.PdfReader(f))
    except FileNotFoundError:
        raise ValueError(f"PDF file not found: {pdf_path}")
    except Exception as e:
        raise ValueError(f"Could not read PDF: {e}")


def extract_text_from_upload(uploaded_file) -> str:
    """
    Extract all text from a Streamlit UploadedFile object.
    Works with the file-like object Streamlit provides after st.file_uploader().
    Returns a single string with all pages joined by newlines.
    Raises ValueError if the file cannot be parsed.
    """
    try:
        bytes_data = uploaded_file.read()
        reader = PyPDF2.PdfReader(io.BytesIO(bytes_data))
        return _parse_reader(reader)
    except Exception as e:
        raise ValueError(f"Could not parse uploaded PDF: {e}")


def _parse_reader(reader: PyPDF2.PdfReader) -> str:
    """
    Internal helper: extract and join text from all pages of a PdfReader.
    Raises ValueError if no text is found (e.g. scanned image PDF).
    """
    pages = []
    for page in reader.pages:
        text = page.extract_text()
        if text:
            pages.append(text.strip())

    if not pages:
        raise ValueError(
            "No extractable text found in this PDF. "
            "Scanned or image-only PDFs are not supported."
        )

    return "\n\n".join(pages)
