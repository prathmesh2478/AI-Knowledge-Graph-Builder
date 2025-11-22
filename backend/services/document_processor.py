import PyPDF2
from docx import Document
import os
from typing import Tuple

class DocumentProcessor:
    @staticmethod
    def extract_text_from_pdf(file_path: str) -> str:
        """Extract text from PDF file"""
        text = ""
        with open(file_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            for page in reader.pages:
                text += page.extract_text() + "\n"
        return text
    
    @staticmethod
    def extract_text_from_txt(file_path: str) -> str:
        """Extract text from TXT file"""
        with open(file_path, 'r', encoding='utf-8') as file:
            return file.read()
    
    @staticmethod
    def extract_text_from_docx(file_path: str) -> str:
        """Extract text from DOCX file"""
        doc = Document(file_path)
        text = ""
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        return text
    
    @staticmethod
    def process_document(file_path: str) -> Tuple[str, str]:
        """Process document based on file type and return text"""
        file_extension = os.path.splitext(file_path)[1].lower()
        
        if file_extension == '.pdf':
            return DocumentProcessor.extract_text_from_pdf(file_path), 'pdf'
        elif file_extension == '.txt':
            return DocumentProcessor.extract_text_from_txt(file_path), 'txt'
        elif file_extension == '.docx':
            return DocumentProcessor.extract_text_from_docx(file_path), 'docx'
        else:
            raise ValueError(f"Unsupported file type: {file_extension}")