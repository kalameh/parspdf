# ParsPDF Tutorial

> فارسی: [TUTORIAL.fa.md](TUTORIAL.fa.md)

From installation to clean Markdown, step by step.

## 1. Install

Python 3.9+ is required. The core install pulls in `pypdf` and `pdfplumber`:

```bash
git clone https://github.com/<your-username>/parspdf.git
cd parspdf
pip install -e .
```

Optional extras:

```bash
pip install -e ".[ocr]"     # local Tesseract OCR support (pypdfium2, pytesseract, Pillow)
pip install -e ".[vision]"  # vision-model support (pypdfium2, Pillow)
```

For Tesseract you also need the engine itself with Persian data, e.g. on Debian/Ubuntu:

```bash
sudo apt install tesseract-ocr tesseract-ocr-fas
```

## 2. First extraction

```bash
parspdf extract input.pdf -o output.md
```

Without `-o`, the Markdown goes to stdout. The default mode is `hybrid`.

## 3. Understand the modes

| Mode | What it does |
|---|---|
| `hybrid` | Diagnoses every page first: healthy pages are extracted directly, glyph/order problems are repaired algorithmically, and only scanned or badly broken pages go to OCR/Vision. **Recommended.** |
| `fast` | Text-layer extraction + algorithmic repair only; never calls OCR. Fast and fully offline. |
| `ocr` | Sends pages through the selected OCR engine. |

```bash
parspdf extract input.pdf -o output.md --mode fast
parspdf extract scan.pdf -o output.md --mode ocr --ocr-engine tesseract
```

## 4. Read the diagnostics report

Add `--report` to see *why* each page was handled the way it was:

```bash
parspdf extract input.pdf -o output.md --mode hybrid --report report.json
```

For every page the report records the character count, the presentation-form ratio, the corrupted-character ratio, a quality score, and the chosen action: `clean` (extract as-is), `repair` (fix glyphs/order), or `ocr` (page needs OCR/Vision).

## 5. Scanned PDFs: Tesseract

```bash
parspdf extract scan.pdf -o output.md --ocr-engine tesseract
```

ParsPDF renders pages with `pypdfium2` and reads them with `pytesseract` using the `fas+eng` language pair, so the `fas` traineddata must be installed (step 1).

## 6. Scanned PDFs: vision model

```bash
export OPENAI_API_KEY=...
parspdf extract scan.pdf -o output.md --ocr-engine vision --vision-model gpt-4o-mini
```

The vision backend speaks the OpenAI chat-completions format (default base URL `https://api.openai.com/v1`), so OpenAI-compatible providers work too when the client is pointed at them from code. Pages are rendered to PNG and transcribed by the model. Only pages diagnosed as needing OCR are sent — a mostly-digital book costs only a few vision calls.

## 7. Common problems

- **`tesseract: command not found` / `fas` data missing** — install the system package and its Persian language data (step 1); the Python package alone is not enough.
- **A scanned book produced empty output in `hybrid` mode** — you probably did not select an OCR engine. With `--ocr-engine none` (the default), pages diagnosed as `ocr` have no engine to go to; add `--ocr-engine tesseract` or `vision`.
- **Persian text still looks reversed in the output** — check the report: if the page's action was `clean` but the text is visually ordered, the heuristics missed it; re-run that file with `--mode ocr` and a suitable engine, and please open an issue with the report attached.
- **Latin words or numbers got mangled** — the repair stage is designed to leave them untouched; if a specific file breaks this, include its `report.json` in an issue.
- **Vision calls are slow/expensive on a long book** — that is exactly what `hybrid` is for: keep `--mode hybrid` so only broken pages are sent to the model.
