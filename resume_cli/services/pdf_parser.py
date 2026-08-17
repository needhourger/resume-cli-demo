from pathlib import Path

from pypdf import PdfReader
from pypdf.errors import PdfReadError, PyPdfError

from resume_cli.utils.exceptions import (
    PDFEmptyError,
    PDFInvalidFormatError,
    PDFNotFoundError,
    PDFReadError,
)


class PDFParserService:
    """Service responsible for reading, validating, and extracting text from PDF files."""

    @staticmethod
    def extract_text(pdf_path: str | Path) -> str:
        """Extract text from local PDF file with strict error handling.
        
        Args:
            pdf_path: Path to the PDF file.
            
        Returns:
            Extracted text content as a cleaned string.
            
        Raises:
            PDFNotFoundError: If the file does not exist.
            PDFInvalidFormatError: If the file is not a valid PDF.
            PDFReadError: If the PDF cannot be opened or parsed.
            PDFEmptyError: If the PDF has no readable text.
        """
        path = Path(pdf_path)

        # 1. Check file existence
        if not path.exists() or not path.is_file():
            raise PDFNotFoundError(str(path))

        # 2. Check file extension
        if path.suffix.lower() != ".pdf":
            raise PDFInvalidFormatError(str(path), f"文件扩展名为 '{path.suffix}'，预期为 '.pdf'")

        # 3. Check PDF magic number header (%PDF-)
        try:
            with open(path, "rb") as f:
                header = f.read(5)
                if not header.startswith(b"%PDF-"):
                    raise PDFInvalidFormatError(str(path), "文件头缺少标准的 '%PDF-' 标识，文件可能损坏或伪造")
        except PermissionError:
            raise PDFReadError(str(path), "无文件读取权限")
        except Exception as e:
            if isinstance(e, PDFInvalidFormatError):
                raise e
            raise PDFReadError(str(path), f"打开文件失败: {e!s}")

        # 4. Parse PDF pages
        try:
            reader = PdfReader(str(path))
            if reader.is_encrypted:
                try:
                    # Attempt decrypt with empty password
                    reader.decrypt("")
                except Exception:
                    raise PDFReadError(str(path), "PDF 文件已被密码加密，无法读取")

            extracted_pages = []
            for i, page in enumerate(reader.pages):
                page_text = page.extract_text()
                if page_text:
                    extracted_pages.append(page_text.strip())

            full_text = "\n\n".join(extracted_pages).strip()

            # 5. Check if extracted text is empty
            if not full_text:
                raise PDFEmptyError(str(path))

            return full_text

        except (PdfReadError, PyPdfError) as e:
            raise PDFReadError(str(path), f"PDF 解析库报错: {e!s}")
        except PDFEmptyError:
            raise
        except PDFReadError:
            raise
        except Exception as e:
            raise PDFReadError(str(path), f"未知解析异常: {e!s}")
