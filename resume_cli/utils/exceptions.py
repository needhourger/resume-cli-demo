"""Custom exception hierarchy for resume-cli"""


class ResumeCLIError(Exception):
    """Base exception for all resume-cli errors."""

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class PDFError(ResumeCLIError):
    """Base exception for PDF-related errors."""


class PDFNotFoundError(PDFError):
    """Raised when PDF file does not exist."""
    def __init__(self, path: str):
        super().__init__(f"PDF 文件不存在: {path}")


class PDFInvalidFormatError(PDFError):
    """Raised when the file is not a valid PDF."""
    def __init__(self, path: str, reason: str = "文件后缀或格式不是 PDF"):
        super().__init__(f"无效的 PDF 文件 ({reason}): {path}")


class PDFReadError(PDFError):
    """Raised when PDF cannot be read or parsed."""
    def __init__(self, path: str, reason: str):
        super().__init__(f"无法读取 PDF 文件 ({path}): {reason}")


class PDFEmptyError(PDFError):
    """Raised when PDF contains no extractable text."""
    def __init__(self, path: str):
        super().__init__(f"PDF 文本内容为空或可能为扫描件图片: {path}")


class JDError(ResumeCLIError):
    """Base exception for JD-related errors."""


class JDNotFoundError(JDError):
    """Raised when JD file does not exist."""
    def __init__(self, path: str):
        super().__init__(f"JD 文件不存在: {path}")


class JDEmptyError(JDError):
    """Raised when JD file is empty."""
    def __init__(self, path: str):
        super().__init__(f"JD 岗位描述内容为空: {path}")


class LLMError(ResumeCLIError):
    """Base exception for LLM and response parsing errors."""


class LLMCallError(LLMError):
    """Raised when calling AI API fails."""
    def __init__(self, reason: str):
        super().__init__(f"AI 模型调用失败: {reason}")


class JSONParseError(LLMError):
    """Raised when LLM output cannot be parsed as JSON."""
    def __init__(self, raw_text: str, reason: str):
        super().__init__(f"AI 返回内容非有效 JSON ({reason})")
        self.raw_text = raw_text


class SchemaValidationError(LLMError):
    """Raised when JSON does not conform to expected schema."""
    def __init__(self, detail: str):
        super().__init__(f"AI 返回数据未能通过结构校验: {detail}")
