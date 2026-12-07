# ParsPDF

> فارسی: [README.fa.md](README.fa.md)

Clean extraction of Persian text from PDF files with a hybrid pipeline and Markdown output.

## How it works

1. **Per-page quality diagnostics:** each page is checked — is the embedded text layer healthy, does it contain reversed or detached glyphs, or is the page a scan?
2. **Fast algorithmic repair:** pages whose only problems are font mapping (Arabic Presentation Forms) or reversed visual RTL order are repaired without OCR, keeping Latin words and numbers intact.
3. **OCR / Vision-LLM fallback:** only genuinely scanned or broken pages are sent to Tesseract OCR or a vision model.
4. **Table extraction:** tables in the PDF are converted directly into standard Markdown tables.

## Features

- Three extraction modes: `hybrid` (recommended), `fast`, and `ocr`
- Optional OCR engines: local Tesseract (`fas`+`eng`) or an OpenAI-compatible vision model
- JSON diagnostics report per run (`--report`)
- Repairs presentation-form glyphs and visual-order RTL text without mangling embedded English words and digits

## Requirements

- Python 3.9 or newer
- Core dependencies (installed automatically): `pypdf`, `pdfplumber`
- For OCR extras: `pip install -e ".[ocr]"` (Tesseract) or `pip install -e ".[vision]"` (vision models); Tesseract itself must be installed on the system with the `fas` language data

## Quick start

```bash
pip install -e .

# Hybrid extraction (recommended)
parspdf extract input.pdf -o output.md --mode hybrid --report report.json

# Extraction with a Vision LLM for scanned pages
OPENAI_API_KEY=... parspdf extract scan.pdf -o output.md --ocr-engine vision --vision-model gpt-4o-mini
```

## Running the tests

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## License

MIT — see [LICENSE](LICENSE). Copyright (c) Kalameh.
