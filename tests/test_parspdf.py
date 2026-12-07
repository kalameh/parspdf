"""Unit tests for parspdf."""

import tempfile
import unittest
from pathlib import Path

from pypdf import PdfWriter

from parspdf.diagnostics import diagnose_page_text
from parspdf.extractor import _format_markdown_table, extract_pdf
from parspdf.fixer import fix_persian_pdf_text, normalize_presentation_forms, reverse_visual_rtl_line


class _DummyOCRBackend:
    def extract_page(self, pdf_path: Path, page_index: int) -> str:
        return "متن استخراج‌شده توسط OCR آزمایشی برای صفحه اسکن‌شده."


class TestParsPDF(unittest.TestCase):
    def test_presentation_form_normalization(self) -> None:
        # Arabic Presentation Forms for "سلام" (س ل ا م)
        pres = "\uFEB3\uFEE0\uFE8E\uFEE1"
        self.assertEqual(normalize_presentation_forms(pres), "سلام")

    def test_bidi_reversal_preserves_english_and_numbers(self) -> None:
        # Visual RTL line storing "نسخه 2.5 ابزار Python عالی است" in reverse
        visual = "تسا یلاع Python رازبا 2.5 هخسن"
        logical = reverse_visual_rtl_line(visual)
        self.assertEqual(logical, "نسخه 2.5 ابزار Python عالی است")

    def test_diagnostics_detects_clean_repair_and_ocr(self) -> None:
        clean_diag = diagnose_page_text("این یک متن سالم فارسی است که در این صفحه قرار دارد و مشکلی ندارد.")
        self.assertEqual(clean_diag.recommended_action, "clean")

        rev_diag = diagnose_page_text("نیا کی نتم هتشگرب تسا هک رد نیا هحفص رارق دراد و زا نآ هدافتسا یم دوش.")
        self.assertEqual(rev_diag.recommended_action, "repair")
        self.assertTrue(rev_diag.likely_reversed)

        empty_diag = diagnose_page_text("   ")
        self.assertEqual(empty_diag.recommended_action, "ocr")

    def test_markdown_table_formatter(self) -> None:
        md = _format_markdown_table([["نام", "مقدار"], ["کتاب", "۱۲۰"]])
        self.assertIn("| نام | مقدار |", md)
        self.assertIn("| --- | --- |", md)
        self.assertIn("| کتاب | ۱۲۰ |", md)

    def test_hybrid_extract_routes_blank_page_to_ocr(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            pdf_path = Path(tmp) / "blank.pdf"
            writer = PdfWriter()
            writer.add_blank_page(width=595, height=842)
            with pdf_path.open("wb") as f:
                writer.write(f)

            report = extract_pdf(pdf_path, mode="hybrid", ocr_backend=_DummyOCRBackend())
            self.assertEqual(report.total_pages, 1)
            self.assertEqual(report.ocr_pages_used, [1])
            self.assertIn("OCR آزمایشی", report.markdown)


if __name__ == "__main__":
    unittest.main()
