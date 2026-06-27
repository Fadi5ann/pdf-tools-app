from fastapi import FastAPI, UploadFile, File, Query
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
import shutil
import os
from pathlib import Path
from uuid import uuid4

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


UPLOAD_DIR = "uploads"
OUTPUT_DIR = "outputs"

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)


@app.get("/")
def home():
    return {"message": "PDF Tools API is running"}


@app.post("/compress-image")
async def compress_image(
    file: UploadFile = File(...),
    level: str = Query("recommended"),
    convert_to_webp: bool = Query(False)
):
    from backend.image_tools import compress_image_file

    safe_name = f"{uuid4()}_{file.filename}"
    input_path = os.path.join(UPLOAD_DIR, safe_name)

    output_base_name = f"compressed_{Path(file.filename).stem}"
    output_path = os.path.join(OUTPUT_DIR, output_base_name)

    with open(input_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    final_output_path = compress_image_file(
        input_path=input_path,
        output_path=output_path,
        level=level,
        convert_to_webp=convert_to_webp
    )

    return FileResponse(
        final_output_path,
        media_type="application/octet-stream",
        filename=Path(final_output_path).name
    )


@app.post("/compress-pdf")
async def compress_pdf(file: UploadFile = File(...)):
    from backend.pdf_tools import compress_pdf_file

    input_path = os.path.join(UPLOAD_DIR, file.filename)
    output_path = os.path.join(OUTPUT_DIR, "compressed_" + file.filename)

    with open(input_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    compress_pdf_file(input_path, output_path)

    return FileResponse(
        output_path,
        media_type="application/pdf",
        filename="compressed_" + file.filename
    )

@app.post("/merge-pdf")
async def merge_pdf(files: list[UploadFile] = File(...)):
    from backend.pdf_tools import merge_pdf_files

    input_paths = []

    for file in files:
        input_path = os.path.join(UPLOAD_DIR, file.filename)

        with open(input_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        input_paths.append(input_path)

    output_path = os.path.join(OUTPUT_DIR, "merged.pdf")

    merge_pdf_files(input_paths, output_path)

    return FileResponse(
        output_path,
        media_type="application/pdf",
        filename="merged.pdf"
    )


@app.post("/split-pdf")
async def split_pdf(file: UploadFile = File(...)):
    from backend.pdf_tools import split_pdf_file

    input_path = os.path.join(UPLOAD_DIR, file.filename)
    output_folder = os.path.join(OUTPUT_DIR, "split_pages")
    zip_output_path = os.path.join(OUTPUT_DIR, "split_pdf.zip")

    with open(input_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    split_pdf_file(input_path, output_folder, zip_output_path)

    return FileResponse(
        zip_output_path,
        media_type="application/zip",
        filename="split_pdf.zip"
    )