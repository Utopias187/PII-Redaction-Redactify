# tests/test_regex.py

import pytest

from core.policy import load_policy
from core.detect_regex import find_regex_spans
from core.resolve import merge_spans


def test_email_detection():
    policy = load_policy("configs/policy.yaml")
    text = "Contact me at user@example.com please."
    spans = find_regex_spans(text, policy)
    emails = [s for s in spans if s.ent == "EMAIL"]
    assert len(emails) == 1
    assert text[emails[0].start:emails[0].end] == "user@example.com"


@pytest.mark.parametrize(
    "number",
    ["+44 20 7946 0958", "+44 (0)20 7946 0958", "+52 55 1234 5678", "+33 1 23 45 67 89", "+1 555-123-4567"],
)
def test_international_phone_numbers_are_found_whole(number):
    policy = load_policy("configs/policy.yaml")
    spans = merge_spans(find_regex_spans(f"Call {number} now", policy))

    assert [(s.ent, s.start, s.end) for s in spans] == [("PHONE", 5, 5 + len(number))]
