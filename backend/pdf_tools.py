import os
import zipfile
import pikepdf
from pypdf import PdfReader, PdfWriter


def compress_pdf_file(input_path, output_path):
    pdf = pikepdf.open(input_path)

    pdf.save(
        output_path,
        compress_streams=True,
        object_stream_mode=pikepdf.ObjectStreamMode.generate,
        linearize=True
    )

    pdf.close()


def merge_pdf_files(input_paths, output_path):
    writer = PdfWriter()

    for path in input_paths:
        writer.append(path)

    with open(output_path, "wb") as output_file:
        writer.write(output_file)


def split_pdf_file(input_path, output_folder, zip_output_path):
    os.makedirs(output_folder, exist_ok=True)

    reader = PdfReader(input_path)

    for page_number, page in enumerate(reader.pages, start=1):
        writer = PdfWriter()
        writer.add_page(page)

        page_output_path = os.path.join(output_folder, f"page_{page_number}.pdf")

        with open(page_output_path, "wb") as output_file:
            writer.write(output_file)

    with zipfile.ZipFile(zip_output_path, "w") as zip_file:
        for filename in os.listdir(output_folder):
            file_path = os.path.join(output_folder, filename)
            zip_file.write(file_path, filename)