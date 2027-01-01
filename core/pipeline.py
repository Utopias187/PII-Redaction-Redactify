# core/pipeline.py

from __future__ import annotations

from typing import Tuple, List, Iterable, Optional

from .models import Span
from .policy import load_policy, Policy
from .detect_regex import find_regex_spans
from .detect_ner import ner_spans
from .resolve import merge_spans
from .transform import apply_actions


def collect_spans(
    text: str, policy: Policy, allowed_entities: Optional[Iterable[str]] = None
) -> List[Span]:
    # 1) Deterministic PII (regex), 2) unstructured PII (spaCy NER)
    spans = find_regex_spans(text, policy) + ner_spans(text, policy)

    # Filter before merging, so an unchosen category can't replace a chosen one
    if allowed_entities is not None:
        allowed_set = set(allowed_entities)
        spans = [s for s in spans if s.ent in allowed_set]

    # Splitting an overlap can leave only spaces or punctuation, which hides nothing
    return [
        s
        for s in merge_spans(spans)
        if any(c.isalnum() for c in text[s.start:s.end])
    ]


def redact_text(
    text: str,
    policy_path: str = "configs/policy.yaml",
    mode: str = "placeholder",
    allowed_entities: Optional[Iterable[str]] = None,
) -> Tuple[str, List[Span]]:
    """
    Redact text using the given policy and mode.

    allowed_entities:
      - If None: use all entities defined in policy.
      - If iterable: only spans whose ent is in this set will be redacted.
    """
    policy = load_policy(policy_path)
    spans = collect_spans(text, policy, allowed_entities)
    redacted = apply_actions(text, spans, policy, mode)
    return redacted, spans
