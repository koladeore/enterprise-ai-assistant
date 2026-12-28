from io import BytesIO

from starlette.concurrency import run_in_threadpool

from pypdf import PdfReader

from docx import Document as WordDocument

from langchain_core.documents import (
    Document as LangChainDocument
)

from enterprise_ai_assistant.core.exceptions import (
    InvalidDocumentError
)


class DocumentLoader:

    @staticmethod
    async def aload(
        content: bytes,
        file_type: str
    ) -> list[LangChainDocument]:
        return await run_in_threadpool(
            DocumentLoader.load,
            content,
            file_type
        )

    @staticmethod
    def load(
        content: bytes,
        file_type: str
    ) -> list[LangChainDocument]:

        try:

            match file_type:

                case "pdf":
                    documents = DocumentLoader._load_pdf(
                        content
                    )

                case "docx":
                    documents = DocumentLoader._load_docx(
                        content
                    )

                case "txt":
                    documents = DocumentLoader._load_txt(
                        content
                    )

                case _:
                    raise InvalidDocumentError(
                        "Unsupported file type"
                    )

        except InvalidDocumentError:
            raise

        except Exception as error:
            raise InvalidDocumentError(
                "Unable to extract document content"
            ) from error

        documents = [
            document
            for document in documents
            if document.page_content.strip()
        ]

        if not documents:
            raise InvalidDocumentError(
                "No readable text found in document"
            )

        return documents

    @staticmethod
    def _load_pdf(
        content: bytes
    ) -> list[LangChainDocument]:

        reader = PdfReader(BytesIO(content))

        documents = []

        for index, page in enumerate(reader.pages):

            text = page.extract_text() or ""

            documents.append(
                LangChainDocument(
                    page_content=text,
                    metadata={
                        "page_number": index + 1
                    }
                )
            )

        return documents

    @staticmethod
    def _load_docx(
        content: bytes
    ) -> list[LangChainDocument]:

        document = WordDocument(BytesIO(content))

        text = "\n".join(
            paragraph.text
            for paragraph in document.paragraphs
        )

        return [
            LangChainDocument(
                page_content=text,
                metadata={}
            )
        ]

    @staticmethod
    def _load_txt(
        content: bytes
    ) -> list[LangChainDocument]:

        text = content.decode("utf-8-sig")

        return [
            LangChainDocument(
                page_content=text,
                metadata={}
            )
        ]
