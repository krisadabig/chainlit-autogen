import docx

def parse_docx(file_path: str) -> str:
    """
    Parses a .docx file and returns its content as a string.
    Extracts text from paragraphs and tables.
    """
    try:
        doc = docx.Document(file_path)
        full_text = []

        # Extract paragraphs
        for para in doc.paragraphs:
            if para.text.strip():
                full_text.append(para.text)

        # Extract tables (often used in specs for data dictionaries etc.)
        for table in doc.tables:
            for row in table.rows:
                row_text = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if row_text:
                    full_text.append(" | ".join(row_text))

        return "\n".join(full_text)
    except Exception as e:
        return f"Error reading .docx file: {str(e)}"
