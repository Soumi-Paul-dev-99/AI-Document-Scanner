
import io
import csv

from pypdf import PdfReader
from docx import Document
from openpyxl import load_workbook
import xlrd


def extract_document(file_name, file_bytes):

    extension = file_name.split(".")[-1].lower()

    text = ""

    # PDF

    if extension == "pdf":

        pdf = PdfReader(io.BytesIO(file_bytes))

        for page in pdf.pages:

            text += (page.extract_text() or "") + "\n"

    # DOCX

    elif extension == "docx":

        doc = Document(io.BytesIO(file_bytes))

        for paragraph in doc.paragraphs:

            text += paragraph.text + "\n"

        for table in doc.tables:

            for row in table.rows:

                text += " | ".join(
                    cell.text for cell in row.cells
                ) + "\n"

    # XLSX

    elif extension == "xlsx":

        workbook = load_workbook(
            io.BytesIO(file_bytes),
            read_only=True,
            data_only=True
        )

        for sheet in workbook.worksheets:

            text += f"\nSheet: {sheet.title}\n"

            for row in sheet.iter_rows(values_only=True):

                text += " | ".join(
                    str(value) if value is not None else ""
                    for value in row
                ) + "\n"

        workbook.close()

    # XLS

    elif extension == "xls":

        workbook = xlrd.open_workbook(
            file_contents=file_bytes
        )

        for sheet in workbook.sheets():

            text += f"\nSheet: {sheet.name}\n"

            for row_index in range(sheet.nrows):

                row = sheet.row_values(row_index)

                text += " | ".join(
                    str(value) for value in row
                ) + "\n"

    # CSV

    elif extension == "csv":

        decoded = file_bytes.decode(
            "utf-8-sig",
            errors="replace"
        )

        reader = csv.reader(io.StringIO(decoded))

        for row in reader:

            text += " | ".join(row) + "\n"

    # TXT

    elif extension == "txt":

        text = file_bytes.decode(
            "utf-8",
            errors="replace"
        )

    else:

        raise ValueError("Unsupported file format")

    if not text.strip():

        raise ValueError("No readable text found")

    return text
