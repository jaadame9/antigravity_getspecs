import os
from pypdf import PdfReader

pdfs = [
    "DownloadedSpecs/FAGOR_FURS360B.pdf",
    "DownloadedSpecs/ON_SEMI_MURS360BT3G.pdf",
    "DownloadedSpecs/VISHAY_MURS360S-E352T.pdf",
    "DownloadedSpecs/COMCHIP_ES2JB-HF.pdf"
]

for pdf_path in pdfs:
    txt_path = pdf_path.replace(".pdf", ".txt")
    if os.path.exists(pdf_path):
        reader = PdfReader(pdf_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        with open(txt_path, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"Extracted {pdf_path} to {txt_path}")
    else:
        print(f"File not found: {pdf_path}")
