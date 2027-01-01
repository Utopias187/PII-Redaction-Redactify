import pymupdf

from core.redact_pdf import redact_pdf_bytes

NAME = "John Smith"
EMAIL = "john.smith@example.com"


def make_pdf() -> bytes:
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_text((72, 72), f"{NAME} lives in Austin.")
    page.insert_text((72, 100), f"Email: {EMAIL}")
    page.insert_link(
        {"kind": pymupdf.LINK_URI, "from": pymupdf.Rect(72, 200, 250, 220), "uri": f"mailto:{EMAIL}"}
    )
    doc.set_metadata({"author": NAME, "title": f"Record for {NAME}"})
    doc.set_toc([[1, f"Record for {NAME}", 1]])
    return doc.tobytes()


def open_pdf(data: bytes) -> pymupdf.Document:
    return pymupdf.open(stream=data, filetype="pdf")


def test_detected_text_is_removed():
    text = open_pdf(redact_pdf_bytes(make_pdf()))[0].get_text()

    assert NAME not in text
    assert EMAIL not in text


def test_author_and_title_are_removed():
    metadata = open_pdf(redact_pdf_bytes(make_pdf())).metadata

    assert not metadata["author"]
    assert not metadata["title"]


def test_links_are_removed():
    assert open_pdf(redact_pdf_bytes(make_pdf()))[0].get_links() == []


def test_bookmarks_are_removed():
    assert open_pdf(redact_pdf_bytes(make_pdf())).get_toc() == []


def test_only_chosen_categories_are_redacted():
    redacted = redact_pdf_bytes(make_pdf(), allowed_entities=["EMAIL"])
    text = open_pdf(redacted)[0].get_text()

    assert NAME in text
    assert EMAIL not in text
