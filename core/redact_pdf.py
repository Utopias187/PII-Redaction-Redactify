# core/redact_pdf.py

from __future__ import annotations

from typing import Iterable, Optional

import pymupdf

from .pipeline import collect_spans
from .policy import load_policy


def redact_pdf_bytes(
    data: bytes,
    policy_path: str = "configs/policy.yaml",
    mode: str = "blackout",
    allowed_entities: Optional[Iterable[str]] = None,
) -> bytes:
    """
    Visually redact a PDF in-memory using blackout/whiteout rectangles.

    - Keeps layout and formatting.
    - Works for text-based PDFs (not scanned image-only PDFs).
    - Uses the same policy / regex / NER you use for text redaction.
    - Removes what can hold personal information outside the page text: the title,
      author and other metadata, bookmarks, links, attachments and hidden text.

    mode:
      - "blackout": black rectangles over PII
      - "whiteout": white rectangles over PII

    allowed_entities:
      - If None: use all entities defined in policy.
      - If iterable: only these entities are redacted.

    Returns:
      redacted PDF as bytes.
    """
    if mode not in ("blackout", "whiteout"):
        # Non-visual modes don't make sense here; default to blackout.
        mode = "blackout"

    policy = load_policy(policy_path)
    allowed = None if allowed_entities is None else set(allowed_entities)
    fill_color = (0, 0, 0) if mode == "blackout" else (1, 1, 1)

    with pymupdf.open(stream=data, filetype="pdf") as doc:
        for page in doc:
            page_text = page.get_text("text")

            for span in collect_spans(page_text, policy, allowed):
                # Search for this substring on the page and redact all matches
                for rect in page.search_for(page_text[span.start:span.end]):
                    page.add_redact_annot(rect, fill=fill_color)

            page.apply_redactions()

        doc.set_toc([])
        doc.scrub()
        # garbage=4 drops the removed objects from the file itself
        return doc.tobytes(garbage=4, deflate=True)
