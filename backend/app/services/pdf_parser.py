from io import BytesIO

import pdfplumber

from app.services.text_utils import clean_resume_text


class PDFParseError(ValueError):
    pass


def parse_pdf_bytes(data: bytes) -> tuple[str, int, list[str]]:
    warnings: list[str] = []
    try:
        with pdfplumber.open(BytesIO(data)) as pdf:
            page_texts: list[str] = []
            for index, page in enumerate(pdf.pages, start=1):
                text = page.extract_text(x_tolerance=1.5, y_tolerance=3) or ""
                if not text.strip():
                    warnings.append(f"第 {index} 页未提取到文本，可能是扫描件或图片型 PDF")
                page_texts.append(text)
            cleaned = clean_resume_text("\n\n".join(page_texts))
            if not cleaned:
                raise PDFParseError("未从 PDF 中提取到文本，请上传可复制文本的简历 PDF")
            return cleaned, len(pdf.pages), warnings
    except PDFParseError:
        raise
    except Exception as exc:  # pragma: no cover - pdfplumber exception types vary
        raise PDFParseError(f"PDF 解析失败: {exc}") from exc
