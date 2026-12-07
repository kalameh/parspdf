"""Page-level Persian text quality diagnostics for PDF extraction."""

from __future__ import annotations

import re
from dataclasses import dataclass

PRESENTATION_FORMS_RE = re.compile(r"[\uFB50-\uFDFF\uFE70-\uFEFF]")
PUA_OR_REPLACEMENT_RE = re.compile(r"[\uE000-\uF8FF\uFFFD]")
PERSIAN_CHAR_RE = re.compile(r"[\u0600-\u06FF]")

# High-frequency Persian words in reversed visual order (strong signal of RTL reversal)
REVERSED_MARKERS = (
    "تسا",   # است
    "رد",    # در
    "هب",    # به
    "زا",    # از
    "نیا",   # این
    "ار",    # را
    "یم",    # می
    "دش",    # شد
    "اه",    # ها
)
NORMAL_MARKERS = (
    "است",
    "در",
    "به",
    "از",
    "این",
    "را",
    "می",
    "شد",
    "های",
)


@dataclass
class PageDiagnosis:
    page_number: int
    char_count: int
    presentation_form_ratio: float
    corrupted_char_ratio: float
    likely_reversed: bool
    recommended_action: str  # "clean" | "repair" | "ocr"
    quality_score: float


def diagnose_page_text(text: str, page_number: int = 1) -> PageDiagnosis:
    """Inspect extracted text from a PDF page and recommend clean, repair, or OCR."""
    stripped = (text or "").strip()
    char_count = len(stripped)

    if char_count < 15:
        return PageDiagnosis(
            page_number=page_number,
            char_count=char_count,
            presentation_form_ratio=0.0,
            corrupted_char_ratio=1.0,
            likely_reversed=False,
            recommended_action="ocr",
            quality_score=0.0,
        )

    pres_count = len(PRESENTATION_FORMS_RE.findall(stripped))
    corrupt_count = len(PUA_OR_REPLACEMENT_RE.findall(stripped))
    persian_count = len(PERSIAN_CHAR_RE.findall(stripped))

    pres_ratio = pres_count / max(char_count, 1)
    corrupt_ratio = corrupt_count / max(char_count, 1)

    tokens = re.findall(r"\S+", stripped)
    rev_hits = sum(1 for t in tokens if t in REVERSED_MARKERS)
    norm_hits = sum(1 for t in tokens if t in NORMAL_MARKERS)
    likely_reversed = (rev_hits >= 2 and rev_hits > norm_hits) or (pres_ratio > 0.15)

    # Compute quality score
    score = 1.0
    score -= min(corrupt_ratio * 2.5, 0.9)
    score -= min(pres_ratio * 0.6, 0.5)
    if likely_reversed:
        score -= 0.25
    score = max(0.0, min(1.0, round(score, 3)))

    if corrupt_ratio > 0.12 or (persian_count == 0 and pres_count == 0 and corrupt_count > 0):
        action = "ocr"
    elif pres_ratio > 0.05 or likely_reversed:
        action = "repair"
    else:
        action = "clean"

    return PageDiagnosis(
        page_number=page_number,
        char_count=char_count,
        presentation_form_ratio=round(pres_ratio, 3),
        corrupted_char_ratio=round(corrupt_ratio, 3),
        likely_reversed=likely_reversed,
        recommended_action=action,
        quality_score=score,
    )
