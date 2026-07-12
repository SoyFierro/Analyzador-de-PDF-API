from fastapi import UploadFile

ALLOWED_MIME = "application/pdf"
PDF_MAGIC_BYTES = b"%PDF-"


class PdfValidationError(Exception):
    def __init__(self, received_type: str):
        self.received_type = received_type


def validate_pdf_file(file: UploadFile, content: bytes) -> None:
    content_type = file.content_type or ""

    if content_type != ALLOWED_MIME or not content.startswith(PDF_MAGIC_BYTES):
        raise PdfValidationError(received_type=content_type)
