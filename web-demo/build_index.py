# Run this once on your PC (and again if the PDFs change):
#     python web-demo/build_index.py
# It reads the policy PDFs and saves all text pieces ("chunks") in data/chunks.json.
# The Vercel function reads that file, so Vercel does not need the PDFs or any AI model.
import json
import os
import re
from pypdf import PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
PDF_FOLDER = os.path.join(HERE, "..", "data", "policies")
OUTPUT_FILE = os.path.join(HERE, "data", "chunks.json")

CHUNK_SIZE = 800
CHUNK_OVERLAP = 150


def clean_text(text):
    # Remove the header, footer and page-number lines that repeat on every page
    good_lines = []
    for line in text.splitlines():
        if line.startswith("Nordhavn Bank A/S"):
            continue
        if line.startswith("FICTIONAL DOCUMENT"):
            continue
        if line.startswith("Page "):
            continue
        good_lines.append(line.replace("\x7f", "-"))
    return "\n".join(good_lines).strip()


def split_text(text):
    # Cut one page into pieces of about CHUNK_SIZE characters.
    # Each new piece starts with the last CHUNK_OVERLAP characters of the piece before.
    pieces = []
    current = ""
    for line in text.splitlines():
        if len(current) + len(line) > CHUNK_SIZE and current != "":
            pieces.append(current.strip())
            current = current[-CHUNK_OVERLAP:]
        current = current + line + "\n"
    if current.strip() != "":
        pieces.append(current.strip())
    return pieces


def make_title(filename):
    # "NB-POL-101_Business_Account_Opening_Procedure.pdf" -> "Business Account Opening Procedure"
    name = filename.replace(".pdf", "")
    parts = name.split("_")
    words = []
    for part in parts[1:]:
        if part == "SUPERSEDED" or re.match(r"^v[\d.]+$", part):
            continue
        words.append(part)
    return " ".join(words)


def build():
    chunks = []
    for filename in sorted(os.listdir(PDF_FOLDER)):
        if not filename.endswith(".pdf"):
            continue

        reader = PdfReader(os.path.join(PDF_FOLDER, filename))
        doc_id = filename.split("_")[0]
        title = make_title(filename)
        status = "superseded" if "SUPERSEDED" in filename else "current"

        page_number = 1
        for page in reader.pages:
            raw_text = page.extract_text() or ""

            version = ""
            match = re.search(r"\|\s*v([\d.]+)", raw_text)
            if match:
                version = match.group(1)

            for piece in split_text(clean_text(raw_text)):
                chunks.append({
                    "text": piece,
                    "doc_id": doc_id,
                    "title": title,
                    "version": version,
                    "status": status,
                    "page": page_number,
                })
            page_number = page_number + 1
    return chunks


if __name__ == "__main__":
    all_chunks = build()
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(all_chunks, f, ensure_ascii=False)
    print("Chunks saved:", len(all_chunks), "->", OUTPUT_FILE)
