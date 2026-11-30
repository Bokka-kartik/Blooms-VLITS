import docx
import pymupdf
import pytest

from blooms.extract import extract_questions

LINES = ["Unit 1 ---", "1. Define Ohm's law. (Easy)", "", "2) Explain a transformer [Medium]",
         "Q3. Design a rectifier Hard", "   ", "4."]
EXPECTED = [
    {"question": "Unit 1 ---", "difficulty": "Unknown"},
    {"question": "Define Ohm's law.", "difficulty": "Easy"},
    {"question": "Explain a transformer", "difficulty": "Medium"},
    {"question": "Design a rectifier", "difficulty": "Hard"},
]


def test_docx(tmp_path):
    document = docx.Document()
    for line in LINES:
        document.add_paragraph(line)
    path = tmp_path / "bank.docx"
    document.save(path)
    assert extract_questions(path) == EXPECTED


def test_pdf_returns_same_records_as_docx(tmp_path):
    # PDF uploads used to crash because the PDF reader returned plain strings
    pdf = pymupdf.open()
    page = pdf.new_page()
    for i, line in enumerate(LINES):
        page.insert_text((50, 60 + i * 20), line)
    path = tmp_path / "bank.pdf"
    pdf.save(path)
    assert extract_questions(path) == EXPECTED


def test_uppercase_extension(tmp_path):
    document = docx.Document()
    document.add_paragraph("Explain recursion.")
    path = tmp_path / "BANK.DOCX"
    document.save(path)
    assert extract_questions(path) == [{"question": "Explain recursion.", "difficulty": "Unknown"}]


def test_unsupported_type(tmp_path):
    path = tmp_path / "bank.txt"
    path.write_text("Explain recursion.")
    with pytest.raises(ValueError, match="Unsupported"):
        extract_questions(path)
