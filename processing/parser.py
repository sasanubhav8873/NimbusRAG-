import io
import pymupdf
from docx import Document


class DocumentParser:

    SUPPORTED_TYPES = {
        "application/pdf",
        "text/plain",
        "application/vnd.google-apps.document",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    }

    @classmethod
    def parse(cls, content, mime_type):

        if mime_type not in cls.SUPPORTED_TYPES:
            raise ValueError("Unsupported file type")

        if not content:
            raise ValueError("Empty file")

        if mime_type == "application/pdf":
            text = cls.parse_pdf(content)

        elif mime_type == (
            "application/vnd.openxmlformats-"
            "officedocument.wordprocessingml.document"
        ):
            text = cls.parse_docx(content)

        else:
            text = cls.parse_text(content)

        if not text.strip():
            raise ValueError("No extractable text found")

        return text

    @staticmethod
    def parse_pdf(content):

        with pymupdf.open(
            stream=content,
            filetype="pdf",
        ) as document:

            if document.needs_pass:
                raise ValueError("Password-protected PDF")

            return "\n\n".join(
                page.get_text()
                for page in document
            )

    @staticmethod
    def parse_docx(content):

        document = Document(io.BytesIO(content))

        parts = [
            paragraph.text
            for paragraph in document.paragraphs
        ]

        for table in document.tables:
            for row in table.rows:
                parts.append(
                    " | ".join(
                        cell.text for cell in row.cells
                    )
                )

        return "\n".join(parts)

    @staticmethod
    def parse_text(content):

        try:
            return content.decode("utf-8-sig")

        except UnicodeDecodeError:
            return content.decode("latin-1")
