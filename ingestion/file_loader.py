from langchain_community.document_loaders import PyPDFLoader
# pyrefly: ignore [missing-import]
from docx import Document

import os 
# Load PDF
def load_pdf(file_path):
    loader = PyPDFLoader(file_path)
    return loader.load()
    
# Load DOCX
def load_docx(file_path):
    doc = Document(file_path)
    text = "\n".join([
        para.text for para in doc.paragraphs
    ])
    return [{
        "page_content": text,
        "metadata": {
"source": file_path,
"type": "docx"
}
}]
# Load TXT
def load_txt(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        text = file.read()
    return [{
        "page_content": text,
        "metadata": {
            "source": file_path,
            "type": "txt"
        }
    }]
# Universal loader
def load_document(file_path):
    extension = os.path.splitext(file_path)[1].lower()
    if extension == ".pdf":
        return load_pdf(file_path)
    elif extension == ".docx":
        return load_docx(file_path)
    elif extension == ".txt":
        return load_txt(file_path)
    else:
        raise ValueError(f"Unsupported file format: {extension}")