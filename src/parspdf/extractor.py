"""Hybrid Persian PDF-to-Markdown extraction pipeline."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

import pdfplumber
from pypdf import PdfReader

from .diagnostics import PageDiagnosis, diagnose_page_text
from .fixer import fix_persian_pdf_text
from .ocr_backend import PageOCRBackend


@dataclass
class ExtractionReport:
    source_file: str
    total_pages: int
    markdown: str
    pages: list[PageDiagnosis] = field(default_factory=list)
    ocr_pages_used: list[int] = field(default_factory=list)
    repaired_pages: list[int] = field(default_factory=list)


def _format_markdown_table(table: list[list[Optional[str]]]) -> str:
    if not table or not table[0]:
        return ""
    cleaned_rows = [
        [fix_persian_pdf_text(cell or "").replace("\n", " ") for cell in row]
        for row in table
    ]
    col_count = max(len(r) for r in cleaned_rows)
    padded = [r + [""] * (col_count - len(r)) for r in cleaned_rows]

    header = "| " + " | ".join(padded[0]) + " |"
    sep = "| " + " | ".join(["---"] * col_count) + " |"
    body = ["| " + " | ".join(r) + " |" for r in padded[1:]]
    return "\n".join([header, sep, *body])


def extract_pdf(
    pdf_path: Path,
    mode: str = "hybrid",
    ocr_backend: Optional[PageOCRBackend] = None,
    include_tables: bool = True,
) -> ExtractionReport:
    """Extract Persian PDF into clean Markdown using fast, hybrid, or ocr mode."""
    reader = PdfReader(str(pdf_path))
    total_pages = len(reader.pages)
    page_sections: list[str] = []
    diagnoses: list[PageDiagnosis] = []
    ocr_pages: list[int] = []
    repaired_pages: list[int] = []

    plumber_doc = pdfplumber.open(str(pdf_path)) if include_tables else None
    try:
        for idx, page in enumerate(reader.pages):
            page_num = idx + 1
            raw_text = page.extract_text() or ""
            diag = diagnose_page_text(raw_text, page_number=page_num)
            diagnoses.append(diag)

            if mode == "ocr" or (mode == "hybrid" and diag.recommended_action == "ocr"):
                if ocr_backend is not None:
                    page_md = fix_persian_pdf_text(ocr_backend.extract_page(pdf_path, idx))
                    ocr_pages.append(page_num)
                else:
                    # Graceful fallback when OCR backend is not configured
                    page_md = fix_persian_pdf_text(raw_text, reverse_rtl=diag.likely_reversed)
            elif diag.recommended_action == "repair":
                page_md = fix_persian_pdf_text(raw_text, reverse_rtl=diag.likely_reversed)
                repaired_pages.append(page_num)
            else:
                page_md = fix_persian_pdf_text(raw_text, reverse_rtl=False)

            tables_md: list[str] = []
            if plumber_doc is not None:
                extracted_tables = plumber_doc.pages[idx].extract_tables() or []
                for tbl in extracted_tables:
                    md_tbl = _format_markdown_table(tbl)
                    if md_tbl:
                        tables_md.append(md_tbl)

            block = [f"<!-- Page {page_num} (quality={diag.quality_score}, action={diag.recommended_action}) -->"]
            if page_md:
                block.append(page_md)
            block.extend(tables_md)
            page_sections.append("\n\n".join(block))
    finally:
        if plumber_doc is not None:
            plumber_doc.close()

    return ExtractionReport(
        source_file=str(pdf_path),
        total_pages=total_pages,
        markdown="\n\n---\n\n".join(page_sections) + "\n",
        pages=diagnoses,
        ocr_pages_used=ocr_pages,
        repaired_pages=repaired_pages,
    )
