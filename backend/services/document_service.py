from pypdf import PdfReader
from io import BytesIO
import pytesseract

from PIL import Image, ImageOps
from io import BytesIO

pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)
def extract_pdf_text(content: bytes):

    reader = PdfReader(BytesIO(content))

    if reader.is_encrypted:
        raise ValueError("Password-protected PDF")

    if len(reader.pages) > 25:
        raise ValueError("PDF exceeds page limit")

    pages = []

    for index, page in enumerate(reader.pages):

        text = page.extract_text() or ""

        pages.append({
            "page_number": index + 1,
            "text": text,
            "method": "digital",
            "needs_ocr": not bool(text.strip())
        })

    return pages

def extract_image_text(content: bytes):

    with Image.open(BytesIO(content)) as image:

        if image.format not in ("JPEG", "PNG"):
            raise ValueError("Unsupported image format")

        if image.width * image.height > 20_000_000:
            raise ValueError("Image is too large")

        image = ImageOps.exif_transpose(image)

        image = image.convert("RGB")

        text = pytesseract.image_to_string(
            image,
            lang="eng",
            timeout=30
        )

    return text