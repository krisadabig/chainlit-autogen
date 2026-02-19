import docx
import os

def create_doc():
    doc = docx.Document()
    doc.add_heading('Payment Spec (Word)', 0)

    doc.add_paragraph('This is a specification document in Word format.')
    doc.add_paragraph('Priority: High')

    doc.add_heading('Requirements', level=1)
    doc.add_paragraph('1. The system must support credit card payments.')
    doc.add_paragraph('2. The system must support slip upload.')

    table = doc.add_table(rows=1, cols=3)
    hdr_cells = table.rows[0].cells
    hdr_cells[0].text = 'Field'
    hdr_cells[1].text = 'Type'
    hdr_cells[2].text = 'Description'

    row_cells = table.add_row().cells
    row_cells[0].text = 'amount'
    row_cells[1].text = 'decimal'
    row_cells[2].text = 'Transaction amount'

    file_path = os.path.join("specs", "payment_spec.docx")
    doc.save(file_path)
    print(f"Created {file_path}")

if __name__ == "__main__":
    if not os.path.exists("specs"):
        os.makedirs("specs")
    create_doc()
