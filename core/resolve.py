# core/resolve.py

from __future__ import annotations

from dataclasses import replace
from typing import List
from core.models import Span


def merge_spans(primary: List[Span], extra: List[Span] | None = None) -> List[Span]:
    """
    Merge two span lists so that no two spans overlap.

    The higher confidence wins, then the longer span. Whatever the winner does not
    cover stays as its own span, so no detected text is left visible.
    """
    candidates = sorted(
        [*primary, *(extra or [])], key=lambda s: (-s.conf, -s.length(), s.start)
    )

    result: List[Span] = []
    for span in candidates:
        pieces = [(span.start, span.end)]
        for kept in result:
            pieces = [
                (start, end)
                for a, b in pieces
                for start, end in ((a, min(b, kept.start)), (max(a, kept.end), b))
                if start < end
            ]
        result.extend(replace(span, start=start, end=end) for start, end in pieces)

    return sorted(result, key=lambda s: s.start)
