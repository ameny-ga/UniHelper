"""
UniHelp — Document Loader

Handles parsing of PDF, DOCX, and TXT files into plain text.

WHY separate loaders per format?
  Each file format has fundamentally different structure:
  - PDF: pages of rendered content (PyPDF2)
  - DOCX: XML-based paragraphs (python-docx)
  - TXT: raw text (built-in)

  Keeping them in one module with a unified interface means the rest
  of the pipeline never worries about file format details.
"""

import os
from pathlib import Path
from typing import List, Dict

from PyPDF2 import PdfReader
from docx import Document


def load_pdf(file_path: str) -> str:
    """
    Extract all text content from a PDF file.

    Uses PyPDF2 which handles most standard PDFs well.
    Limitation: scanned PDFs (images) won't yield text — would need OCR.

    Args:
        file_path: Absolute or relative path to the PDF file.

    Returns:
        Concatenated text from all pages, separated by newlines.
    """
    reader = PdfReader(file_path)
    pages_text = []
    for page in reader.pages:
        text = page.extract_text()
        if text:
            pages_text.append(text.strip())
    return "\n\n".join(pages_text)


def load_docx(file_path: str) -> str:
    """
    Extract all text content from a DOCX file.

    Reads paragraph-by-paragraph. Tables and images are ignored
    in this MVP version — only paragraph text is extracted.

    Args:
        file_path: Absolute or relative path to the DOCX file.

    Returns:
        Concatenated paragraphs separated by newlines.
    """
    doc = Document(file_path)
    paragraphs = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    return "\n\n".join(paragraphs)


def load_txt(file_path: str) -> str:
    """
    Read a plain text file.

    Args:
        file_path: Absolute or relative path to the TXT file.

    Returns:
        Full file content as a string.
    """
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


# Map file extensions to their loader functions for clean dispatch
_LOADERS = {
    ".pdf": load_pdf,
    ".docx": load_docx,
    ".txt": load_txt,
}

SUPPORTED_EXTENSIONS = set(_LOADERS.keys())


def load_document(file_path: str) -> Dict:
    """
    Load a document from any supported format.

    This is the single entry point the rest of the system uses.
    It detects format by extension and delegates to the right parser.

    Args:
        file_path: Path to the document file.

    Returns:
        Dict with keys:
          - "filename": base name of the file
          - "content":  extracted text
          - "source":   full file path (used for citations)

    Raises:
        ValueError: If the file extension is not supported.
        FileNotFoundError: If the file does not exist.
    """
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    ext = path.suffix.lower()
    if ext not in _LOADERS:
        raise ValueError(
            f"Unsupported file type: {ext}. "
            f"Supported: {', '.join(SUPPORTED_EXTENSIONS)}"
        )

    content = _LOADERS[ext](file_path)
    return {
        "filename": path.name,
        "content": content,
        "source": str(path),
    }


def load_all_documents(directory: str) -> List[Dict]:
    """
    Load all supported documents from a directory.

    Args:
        directory: Path to the directory containing documents.

    Returns:
        List of document dicts (same format as load_document).
    """
    docs = []
    for filename in os.listdir(directory):
        ext = Path(filename).suffix.lower()
        if ext in SUPPORTED_EXTENSIONS:
            full_path = os.path.join(directory, filename)
            try:
                doc = load_document(full_path)
                docs.append(doc)
            except Exception as e:
                # Log but don't crash — skip broken files
                print(f"[WARN] Failed to load {filename}: {e}")
    return docs
