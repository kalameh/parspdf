"""Algorithmic Persian glyph normalization and visual-to-logical BiDi repair."""

from __future__ import annotations

import re
import unicodedata

LTR_RUN_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/@+-]*")
MULTI_SPACE_RE = re.compile(r"[ \t]{2,}")

ARABIC_TO_PERSIAN = str.maketrans({
    "\u064a": "\u06cc",  # ي -> ی
    "\u0643": "\u06a9",  # ك -> ک
    "\u0649": "\u06cc",  # ى -> ی
    "\u0629": "\u0647",  # ة -> ه
})

BRACKET_MIRROR = str.maketrans("()[]{}<>«»", ")(][}{><»«")


def normalize_presentation_forms(text: str) -> str:
    """Convert Arabic Presentation Forms (FB50-FEFF) to standard logical Persian Unicode."""
    normalized = unicodedata.normalize("NFKC", text)
    return normalized.translate(ARABIC_TO_PERSIAN)


def reverse_visual_rtl_line(line: str) -> str:
    """Convert a visually-reversed Persian line back to logical order while preserving LTR runs."""
    # Step 1: temporarily replace LTR tokens (English words, numbers, URLs) with placeholders
    ltr_tokens: list[str] = []

    def _stash(match: re.Match[str]) -> str:
        idx = len(ltr_tokens)
        ltr_tokens.append(match.group(0))
        return f"\uE000{idx}\uE001"

    stashed = LTR_RUN_RE.sub(_stash, line)

    # Step 2: reverse characters and mirror brackets
    reversed_line = stashed[::-1].translate(BRACKET_MIRROR)

    # Step 3: restore placeholders (whose markers were reversed to \uE001<digits>\uE000)
    def _restore(match: re.Match[str]) -> str:
        idx = int(match.group(1)[::-1])
        return ltr_tokens[idx]

    restored = re.sub(r"\uE001(\d+)\uE000", _restore, reversed_line)
    return restored


def fix_persian_pdf_text(text: str, reverse_rtl: bool = False) -> str:
    """Clean extracted PDF text: normalize glyphs, optionally reverse visual RTL, and tidy whitespace."""
    cleaned = normalize_presentation_forms(text)
    fixed_lines: list[str] = []

    for line in cleaned.splitlines():
        stripped = MULTI_SPACE_RE.sub(" ", line).strip()
        if not stripped:
            fixed_lines.append("")
            continue
        if reverse_rtl:
            stripped = reverse_visual_rtl_line(stripped)
        fixed_lines.append(stripped)

    # Collapse excessive blank lines
    out = "\n".join(fixed_lines)
    out = re.sub(r"\n{3,}", "\n\n", out)
    return out.strip()
