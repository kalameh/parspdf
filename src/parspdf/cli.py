"""CLI for parspdf."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

from .extractor import extract_pdf
from .ocr_backend import OpenAIVisionBackend, TesseractBackend


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="parspdf",
        description="Hybrid Persian PDF-to-Markdown extractor.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    ext = sub.add_parser("extract", help="Extract a PDF file to clean Persian Markdown")
    ext.add_argument("input_pdf", type=Path, help="Input PDF path")
    ext.add_argument("-o", "--output", type=Path, help="Output Markdown path (defaults to stdout)")
    ext.add_argument("--mode", choices=("hybrid", "fast", "ocr"), default="hybrid")
    ext.add_argument("--ocr-engine", choices=("none", "tesseract", "vision"), default="none")
    ext.add_argument("--vision-model", default="gpt-4o-mini")
    ext.add_argument("--report", type=Path, help="Optional path to save JSON diagnostics report")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    backend = None
    if args.ocr_engine == "tesseract":
        backend = TesseractBackend()
    elif args.ocr_engine == "vision":
        backend = OpenAIVisionBackend(model=args.vision_model)

    report = extract_pdf(args.input_pdf, mode=args.mode, ocr_backend=backend)

    if args.output:
        args.output.write_text(report.markdown, encoding="utf-8")
        print(f"Saved Markdown to {args.output} ({report.total_pages} pages).")
    else:
        print(report.markdown)

    if args.report:
        summary = {
            "source_file": report.source_file,
            "total_pages": report.total_pages,
            "repaired_pages": report.repaired_pages,
            "ocr_pages_used": report.ocr_pages_used,
            "pages": [asdict(p) for p in report.pages],
        }
        args.report.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
