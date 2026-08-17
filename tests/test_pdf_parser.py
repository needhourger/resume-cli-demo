
import pytest

from examples.generate_samples import create_empty_pdf, create_standard_pdf
from resume_cli.services.pdf_parser import PDFParserService
from resume_cli.utils.exceptions import (
    PDFEmptyError,
    PDFInvalidFormatError,
    PDFNotFoundError,
    PDFReadError,
)


@pytest.fixture(scope="session")
def sample_pdf(tmp_path_factory):
    fn = tmp_path_factory.mktemp("pdf") / "valid_resume.pdf"
    create_standard_pdf(fn, "Name: Alex\nSkills: Python, Docker\nGraduation: 2024.06")
    return fn


@pytest.fixture(scope="session")
def empty_pdf(tmp_path_factory):
    fn = tmp_path_factory.mktemp("pdf") / "empty.pdf"
    create_empty_pdf(fn)
    return fn


def test_extract_text_success(sample_pdf):
    text = PDFParserService.extract_text(sample_pdf)
    assert "Alex" in text
    assert "Python" in text


def test_file_not_found(tmp_path):
    non_existent = tmp_path / "not_found.pdf"
    with pytest.raises(PDFNotFoundError):
        PDFParserService.extract_text(non_existent)


def test_invalid_extension(tmp_path):
    txt_file = tmp_path / "resume.txt"
    txt_file.write_text("hello world")
    with pytest.raises(PDFInvalidFormatError) as exc_info:
        PDFParserService.extract_text(txt_file)
    assert ".txt" in str(exc_info.value)


def test_invalid_header_magic(tmp_path):
    fake_pdf = tmp_path / "fake.pdf"
    fake_pdf.write_bytes(b"NOT_A_PDF_CONTENT_HEADER")
    with pytest.raises(PDFInvalidFormatError):
        PDFParserService.extract_text(fake_pdf)


def test_empty_pdf_content(empty_pdf):
    with pytest.raises(PDFEmptyError):
        PDFParserService.extract_text(empty_pdf)


def test_corrupted_pdf(tmp_path):
    corrupt_pdf = tmp_path / "corrupt.pdf"
    corrupt_pdf.write_bytes(b"%PDF-1.4_CORRUPTED_STREAM_HEADER_CORRUPTED")
    with pytest.raises(PDFReadError):
        PDFParserService.extract_text(corrupt_pdf)
