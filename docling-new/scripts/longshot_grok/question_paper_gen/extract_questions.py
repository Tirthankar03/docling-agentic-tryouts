import logging
import re
from pathlib import Path
from docling.document_converter import DocumentConverter
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling.document_converter import PdfFormatOption

_log = logging.getLogger(__name__)

def extract_questions(pdf_path: str) -> list[str]:
    """Extract questions from a PDF question bank."""
    pipeline_options = PdfPipelineOptions()
    doc_converter = DocumentConverter(
        format_options={
            InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options)
        }
    )

    conv_res = doc_converter.convert(pdf_path)
    markdown = conv_res.document.export_to_markdown()

    # Assume questions are numbered (e.g., "1. What is...", "2. Define...")
    question_pattern = r'^\d+\.\s+(.+?)(?=(?:^\d+\.\s+|\Z))'
    questions = re.findall(question_pattern, markdown, re.MULTILINE | re.DOTALL)
    questions = [q.strip() for q in questions if q.strip()]

    _log.info(f"Extracted {len(questions)} questions")
    return questions

if __name__ == "__main__":
    pdf_path = "./question_bank.pdf"
    questions = extract_questions(pdf_path)
    for i, q in enumerate(questions, 1):
        print(f"Question {i}: {q[:50]}...")