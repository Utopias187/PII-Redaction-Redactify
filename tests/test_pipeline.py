# tests/test_pipeline.py

from core.pipeline import redact_text


def test_redact_basic():
    text = "John Doe's email is john.doe@example.com and phone is (555) 123-4567."
    redacted, spans = redact_text(text, "configs/policy.yaml", mode="placeholder")

    ents = {s.ent for s in spans}
    assert "EMAIL" in ents
    assert "PHONE" in ents

    assert "john.doe@example.com" not in redacted
    assert "(555) 123-4567" not in redacted


def test_same_person_gets_the_same_label():
    text = "John Smith called. Mary Jones answered. John Smith left."
    redacted, _ = redact_text(text)

    assert redacted == "PERSON_1 called. PERSON_2 answered. PERSON_1 left."


def test_weekdays_and_durations_are_not_hidden():
    text = "The office opens on Monday and the plan lasts three years."
    redacted, _ = redact_text(text)

    assert redacted == text


def test_written_dates_are_still_hidden():
    redacted, _ = redact_text("She was born on May 21, 1984.")

    assert "1984" not in redacted


def test_unchosen_category_does_not_hide_a_chosen_one():
    text = "Mail user@example.com today"
    redacted, _ = redact_text(text, allowed_entities=["EMAIL"])

    assert "user@example.com" not in redacted
