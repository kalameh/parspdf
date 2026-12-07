"""parspdf: Hybrid Persian PDF-to-Markdown extractor."""

from .diagnostics import PageDiagnosis, diagnose_page_text
from .extractor import ExtractionReport, extract_pdf
from .fixer import fix_persian_pdf_text

__all__ = [
    "ExtractionReport",
    "PageDiagnosis",
    "diagnose_page_text",
    "extract_pdf",
    "fix_persian_pdf_text",
]
__version__ = "0.1.0"
