import fitz  # PyMuPDF

def extract_text_from_pdf(file_path: str) -> str:
    """
    Extract text from PDF using PyMuPDF.
    Handles multi-page PDFs.
    """

    text = ""

    try:
        doc = fitz.open(file_path)

        if doc.page_count == 0:
            return ""

        for page_num in range(doc.page_count):
            page = doc.load_page(page_num)
            page_text = page.get_text()

            if page_text:
                text += page_text + "\n"

        doc.close()

        return text.strip()

    except Exception as e:
        print(f"PDF extraction error: {e}")
        return ""