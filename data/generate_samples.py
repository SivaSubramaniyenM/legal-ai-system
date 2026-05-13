"""
Run this once to generate sample legal documents under data/samples/.
Produces: one clean PDF, one noisy/scanned-style PDF, one low-quality image.
"""

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from PIL import Image, ImageFilter, ImageEnhance
import random
import os

os.makedirs("./data/samples", exist_ok=True)


def make_clean_pdf():
    path = "./data/samples/case_hartwell_v_donovan.pdf"
    c = canvas.Canvas(path, pagesize=A4)
    w, h = A4

    c.setFont("Helvetica-Bold", 14)
    c.drawString(72, h - 72, "CASE SUMMARY — HARTWELL v. DONOVAN")
    c.setFont("Helvetica", 11)

    lines = [
        "Case No: PSL-2024-0047",
        "Court: Superior Court of New York",
        "Judge: Hon. Margaret Ellis",
        "Date: March 12, 2024",
        "",
        "In the Matter of: Hartwell Industries LLC vs. Donovan Capital Group",
        "",
        "Background:",
        "Plaintiff Hartwell Industries LLC filed a breach of contract claim against",
        "Donovan Capital Group on January 5, 2024. The dispute centers around an",
        "unfulfilled acquisition agreement signed on August 20, 2023, valued at",
        "approximately $4.2 million. Donovan Capital Group withdrew from the deal",
        "on December 15, 2023, citing undisclosed financial irregularities.",
        "",
        "Key Parties:",
        "- Plaintiff: Hartwell Industries LLC (represented by counsel Raymond Specter)",
        "- Defendant: Donovan Capital Group (represented by counsel Linda Park)",
        "",
        "Core Facts:",
        "1. A binding acquisition agreement was executed on August 20, 2023.",
        "2. Defendant withdrew without written notice as required by clause 7(b).",
        "3. Plaintiff suffered demonstrable financial damages of $840,000.",
        "4. No arbitration was attempted prior to filing.",
        "",
        "Outstanding Issues:",
        "- Whether clause 7(b) was materially breached.",
        "- Quantum of damages recoverable under New York contract law.",
    ]

    y = h - 110
    for line in lines:
        c.drawString(72, y, line)
        y -= 18

    c.save()
    print(f"[samples] created: {path}")


def make_noisy_pdf():
    # create a clean page image, add noise to simulate a bad scan
    path_img = "./data/samples/temp_noisy_page.png"
    path_pdf = "./data/samples/notice_marchetti_estate.pdf"

    img = Image.new("RGB", (595, 842), color=(255, 255, 255))
    from PIL import ImageDraw
    draw = ImageDraw.Draw(img)

    text_lines = [
        (72, 72, "LEGAL NOTICE — MARCHETTI ESTATE DISPUTE"),
        (72, 110, "Case No: PSL-2024-0091"),
        (72, 130, "Date: 04/02/2024"),
        (72, 160, "Petitioner: Sofia Marchetti"),
        (72, 180, "Respondent: The Estate of Carlo Marchetti"),
        (72, 220, "Re: Contested inheritance claim regarding property at 14 Birchwood Lane."),
        (72, 250, "Petitioner asserts that a handwritten amendment to the original will,"),
        (72, 270, "dated November 3, 2021, grants her a 40% share of the estate."),
        (72, 290, "Respondents dispute the authenticity of the amendment."),
        (72, 330, "Court: Probate Division, New York"),
        (72, 350, "Next Hearing: May 20, 2024"),
    ]

    for x, y, text in text_lines:
        draw.text((x, y), text, fill=(10, 10, 10))

    # add random noise pixels to simulate scan artifacts
    pixels = img.load()
    for _ in range(3000):
        xi = random.randint(0, 594)
        yi = random.randint(0, 841)
        pixels[xi, yi] = (random.randint(180, 240), random.randint(180, 240), random.randint(180, 240))

    img = img.filter(ImageFilter.GaussianBlur(radius=0.6))
    img.save(path_img)

    # wrap the noisy image into a PDF
    img_obj = Image.open(path_img).convert("RGB")
    img_obj.save(path_pdf, "PDF", resolution=100.0)
    os.remove(path_img)
    print(f"[samples] created: {path_pdf}")


def make_low_quality_image():
    path = "./data/samples/handwritten_note_rhodes.png"

    img = Image.new("RGB", (600, 400), color=(245, 240, 230))
    from PIL import ImageDraw
    draw = ImageDraw.Draw(img)

    lines = [
        (40, 40, "Memo - Internal"),
        (40, 80, "Re: Rhodes v. Altman Holdings"),
        (40, 120, "Case # PSL-2024-0103"),
        (40, 160, "Client confirmed settlement offer of $250,000 was rejected."),
        (40, 200, "Counter-offer expected by April 10, 2024."),
        (40, 240, "Key issue: non-compete clause enforceability."),
        (40, 280, "Note: check governing law — NY or Delaware?"),
        (40, 330, "— H. Litt, 28 March 2024"),
    ]

    for x, y, text in lines:
        draw.text((x, y), text, fill=(40, 40, 60))

    # degrade quality to simulate a photo of a handwritten note
    enhancer = ImageEnhance.Contrast(img)
    img = enhancer.enhance(0.7)
    img = img.filter(ImageFilter.GaussianBlur(radius=1.2))
    img.save(path)
    print(f"[samples] created: {path}")


if __name__ == "__main__":
    make_clean_pdf()
    make_noisy_pdf()
    make_low_quality_image()
    print("\nAll sample documents generated in ./data/samples/")
