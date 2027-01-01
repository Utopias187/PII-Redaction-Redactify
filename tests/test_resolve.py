from core.models import Span
from core.resolve import merge_spans


def ranges(spans):
    return [(s.start, s.end, s.ent) for s in spans]


def test_uncovered_part_of_a_weaker_match_is_kept():
    weaker = Span(0, 10, "PERSON_NAME", 0.85, "ner")
    stronger = Span(5, 20, "EMAIL", 0.99, "regex")

    assert ranges(merge_spans([weaker, stronger])) == [
        (0, 5, "PERSON_NAME"),
        (5, 20, "EMAIL"),
    ]


def test_weaker_match_around_a_stronger_one_is_split():
    weaker = Span(0, 20, "ADDRESS", 0.85, "ner")
    stronger = Span(5, 10, "SSN_US", 0.99, "regex")

    assert ranges(merge_spans([weaker], [stronger])) == [
        (0, 5, "ADDRESS"),
        (5, 10, "SSN_US"),
        (10, 20, "ADDRESS"),
    ]


def test_equal_confidence_prefers_the_longer_match():
    short = Span(3, 15, "PHONE", 0.98, "regex")
    long = Span(0, 15, "PHONE", 0.98, "regex")

    assert ranges(merge_spans([short, long])) == [(0, 15, "PHONE")]
