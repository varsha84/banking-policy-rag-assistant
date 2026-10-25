import os
import re
import shutil
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
import config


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


def load_pages():
    # Same as Level 2, plus a bigger sticky note on every page
    all_pages = []
    for filename in sorted(os.listdir(config.PDF_FOLDER)):
        if not filename.endswith(".pdf"):
            continue

        reader = PdfReader(os.path.join(config.PDF_FOLDER, filename))
        doc_id = filename.split("_")[0]

        if "SUPERSEDED" in filename:
            status = "superseded"
        else:
            status = "current"

        page_number = 1
        for page in reader.pages:
            raw_text = page.extract_text()

            version = ""
            match = re.search(r"\|\s*v([\d.]+)", raw_text)
            if match:
                version = match.group(1)

            all_pages.append({
                "text": clean_text(raw_text),
                "source": filename,
                "doc_id": doc_id,
                "version": version,
                "status": status,
                "page": page_number,
            })
            page_number = page_number + 1
    return all_pages


def split_into_chunks(pages):
    # Cut every page into small pieces. Each piece keeps its page's sticky note.
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.CHUNK_SIZE,
        chunk_overlap=config.CHUNK_OVERLAP,
    )
    chunks = []
    for page in pages:
        pieces = splitter.split_text(page["text"])
        for piece in pieces:
            chunks.append({
                "text": piece,
                "source": page["source"],
                "doc_id": page["doc_id"],
                "version": page["version"],
                "status": page["status"],
                "page": page["page"],
            })
    return chunks

def build_database(chunks):
    # Delete the old database so re-running never creates duplicates
    if os.path.exists(config.CHROMA_FOLDER):
        shutil.rmtree(config.CHROMA_FOLDER)

    # The number-maker (same model as in your experiment file)
    embeddings = HuggingFaceEmbeddings(
        model_name=config.EMBEDDING_MODEL,
        encode_kwargs={"normalize_embeddings": True},
    )

    # Chroma wants two lists: the words, and the labels (document, page...)
    texts = []
    labels = []
    for chunk in chunks:
        texts.append(chunk["text"])
        labels.append({
            "source": chunk["source"],
            "doc_id": chunk["doc_id"],
            "version": chunk["version"],
            "status": chunk["status"],
            "page": chunk["page"],
        })
    
    # Turn every chunk into numbers and save everything on disk
    Chroma.from_texts(
        texts=texts,
        embedding=embeddings,
        metadatas=labels,
        collection_name=config.COLLECTION,
        persist_directory=config.CHROMA_FOLDER,
        collection_metadata={"hnsw:space": "cosine"},
    )
    
if __name__ == "__main__":
    pages = load_pages()
    chunks = split_into_chunks(pages)
    print("Pages:", len(pages), "| Chunks:", len(chunks))

    print("Building database...")
    build_database(chunks)
    print("Done! Saved in the folder:", config.CHROMA_FOLDER)