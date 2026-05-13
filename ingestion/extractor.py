import pdfplumber
import pytesseract
from pdf2image import convert_from_path
from PIL import Image, ImageFilter
import os


def extract_text_from_pdf(filepath: str) -> dict:
    text = _try_pdfplumber(filepath)

    # if pdfplumber pulls less than 100 chars it's probably a scanned doc
    if len(text.strip()) < 100:
        text = _ocr_fallback(filepath)

    return {
        "source": os.path.basename(filepath),
        "extraction_method": "pdfplumber" if len(text.strip()) >= 100 else "ocr",
        "raw_text": text.strip()
    }


def _try_pdfplumber(filepath: str) -> str:
    pages = []
    try:
        with pdfplumber.open(filepath) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    pages.append(page_text)
    except Exception as e:
        print(f"[extractor] pdfplumber failed: {e}")
    return "\n\n".join(pages)


def _ocr_fallback(filepath: str) -> str:
    pages = []
    try:
        images = convert_from_path(filepath, dpi=300)
        for img in images:
            # light preprocessing to help tesseract on noisy scans
            img = img.convert("L")
            img = img.filter(ImageFilter.SHARPEN)
            text = pytesseract.image_to_string(img, config="--psm 6")
            pages.append(text)
    except Exception as e:
        print(f"[extractor] OCR fallback failed: {e}")
    return "\n\n".join(pages)


def extract_from_image(filepath: str) -> dict:
    try:
        img = Image.open(filepath).convert("L")
        img = img.filter(ImageFilter.SHARPEN)
        text = pytesseract.image_to_string(img, config="--psm 6")
    except Exception as e:
        print(f"[extractor] image extraction failed: {e}")
        text = ""

    return {
        "source": os.path.basename(filepath),
        "extraction_method": "ocr",
        "raw_text": text.strip()
    }
