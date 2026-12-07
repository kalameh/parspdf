"""Pluggable OCR and Vision-LLM backends for scanned or severely corrupted PDF pages."""

from __future__ import annotations

import base64
import io
import json
import os
import urllib.request
from pathlib import Path
from typing import Protocol


class PageOCRBackend(Protocol):
    def extract_page(self, pdf_path: Path, page_index: int) -> str:
        ...


def render_page_to_pil(pdf_path: Path, page_index: int, scale: float = 2.0):
    """Render a single PDF page to a PIL Image using pypdfium2."""
    import pypdfium2 as pdfium  # type: ignore

    doc = pdfium.PdfDocument(str(pdf_path))
    try:
        page = doc[page_index]
        bitmap = page.render(scale=scale)
        return bitmap.to_pil()
    finally:
        doc.close()


class TesseractBackend:
    """Local OCR backend using pytesseract (requires tesseract-ocr with fas+eng traineddata)."""

    def __init__(self, lang: str = "fas+eng", scale: float = 2.0) -> None:
        self.lang = lang
        self.scale = scale

    def extract_page(self, pdf_path: Path, page_index: int) -> str:
        import pytesseract  # type: ignore

        img = render_page_to_pil(pdf_path, page_index, scale=self.scale)
        return pytesseract.image_to_string(img, lang=self.lang).strip()


class OpenAIVisionBackend:
    """Vision-LLM backend compatible with OpenAI, OpenRouter, or local Ollama Vision models."""

    def __init__(
        self,
        model: str = "gpt-4o-mini",
        api_key: str | None = None,
        base_url: str = "https://api.openai.com/v1",
        scale: float = 1.8,
    ) -> None:
        self.model = model
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY", "")
        self.base_url = base_url.rstrip("/")
        self.scale = scale

    def extract_page(self, pdf_path: Path, page_index: int) -> str:
        img = render_page_to_pil(pdf_path, page_index, scale=self.scale)
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        b64 = base64.b64encode(buf.getvalue()).decode("ascii")

        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": (
                                "متن این صفحه PDF فارسی را با دقت کامل و بدون تغییر به فرمت Markdown استخراج کن. "
                                "جدول‌ها را به صورت جدول Markdown و اعداد و کلمات انگلیسی را دقیق حفظ کن."
                            ),
                        },
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/png;base64,{b64}"},
                        },
                    ],
                }
            ],
            "temperature": 0.0,
        }
        req = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=90) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return data["choices"][0]["message"]["content"].strip()
