from typing import List, Tuple, Optional
import fitz  # PyMuPDF
from pdf2image import convert_from_path
from PIL import Image


def extract_text_with_pymupdf(pdf_path: str) -> str:
    text_parts: List[str] = []
    with fitz.open(pdf_path) as doc:
        for page in doc:
            text_parts.append(page.get_text())
    return "\n".join(text_parts).strip()


def pdf_to_images(pdf_path: str, dpi: int = 150) -> List[Image.Image]:
    try:
        # Use lower DPI and limit pages to avoid timeouts
        images = convert_from_path(pdf_path, dpi=dpi, first_page=1, last_page=5)
        return images
    except Exception as e:
        print(f"PDF to images error: {e}")
        return []


def get_pdf_metadata(pdf_path: str) -> dict:
    with fitz.open(pdf_path) as doc:
        meta = doc.metadata or {}
        num_pages = doc.page_count
    meta['num_pages'] = num_pages
    return meta
