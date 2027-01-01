# Redactify

[![tests](https://github.com/Utopias187/PII-Redaction-Redactify/actions/workflows/test.yml/badge.svg)](https://github.com/Utopias187/PII-Redaction-Redactify/actions/workflows/test.yml)

Finds personal information in text and PDF files and removes it. Everything runs on your own computer, so documents are never uploaded.

It combines two methods: patterns (regex) for things with a fixed shape, such as emails and card numbers, and a language model (spaCy) for names and places.

**Before**

```text
Patient John Doe visited St. Mary Hospital in Austin on 05/21/1984. Contact: john.doe@clinic.org, phone: (555) 123-4567. SSN: 123-45-6789. Card: 4111-1111-1111-1111.
```

**After**

```text
Patient PERSON_1 visited St. Mary Hospital in ADDRESS_1 on DATE_1. Contact: j******e@clinic.org, phone: (***) ***-4567. SSN: [SSN_US]. Card: [CREDIT_CARD].
```

## What it finds

Names, email addresses, phone numbers, places, dates, US Social Security numbers and credit card numbers. Card numbers in text are also checked with the Luhn formula, which cuts down on false matches.

The same value always gets the same label, so you can still follow who did what: every "John Doe" in a document becomes `PERSON_1`.

A redacted PDF also loses its title, author, bookmarks, links and attachments, because those can name people too.

## Install

Tested with Python 3.13. From the project folder:

```bash
python -m venv .venv
# Windows: .\.venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

## Use the web page

```bash
streamlit run ui/web/app.py
```

Paste text, upload one file, or upload a batch of `.txt` and `.pdf` files. The `documents` folder has made-up bank and medical records to try.

| Mode | Result |
|---|---|
| Placeholder | `PERSON_1`, `ADDRESS_1` |
| Mask | Hides most of an email or phone number |
| Blackout | Covers the text in black. For a single PDF, keeps the page layout |
| Whiteout | The same, in white |

## Use the API

```bash
uvicorn api.main:app --reload
```

Send text to `POST /redact`:

```json
{ "text": "Mail user@example.com or call 555-123-4567" }
```

Interactive documentation is at `http://localhost:8000/docs`. The API accepts text only.

## Settings

[`configs/policy.yaml`](configs/policy.yaml) sets what happens to each kind of information. In the web page, you can also choose which kinds to redact.

## Test

```bash
python -m pytest
```

## Limits

- Automatic detection misses things. Check the result before sharing a document.
- Street addresses and id numbers, such as medical record numbers, have no rule of their own, so they usually stay visible. Cities and states are found.
- Phone numbers from outside the US are found only when they start with `+` and a country code.
- Scanned PDFs aren't supported, because they contain pictures of text.
- Batches of PDFs come back as text files, without the original layout.
