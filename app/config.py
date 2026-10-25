
import os

# Folder of the project, found from the location of this file.
# This way the paths work no matter where you run Python from.
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PDF_FOLDER = os.path.join(BASE_DIR, "data", "policies")
CHROMA_FOLDER = os.path.join(BASE_DIR, "chroma_db")
COLLECTION = "bank_policies"

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
LLM_MODEL = "llama3.2"

CHUNK_SIZE = 800
CHUNK_OVERLAP = 150
TOP_K = 3
MIN_SCORE = 0.20
