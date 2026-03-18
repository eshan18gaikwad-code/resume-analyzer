import pdfplumber

def extract_text_from_pdf(pdf_file):
    text = ""
    try:
        with pdfplumber.open(pdf_file) as pdf:
            for page in pdf.pages:
                text += page.extract_text() or ""
        return text.lower()
    except Exception as e:
        return ""

def extract_text_from_textbox(text):
    return text.lower()