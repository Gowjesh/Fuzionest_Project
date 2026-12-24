"""Configuration constants for the Policy Assistant RAG system."""

PDF_PATH = "data/Leave-Policy-for-Contractual-Employees.pdf"
CHROMA_DIR = "chroma_db"
COLLECTION_NAME = "policy"
EMBED_MODEL = "all-MiniLM-L6-v2"
LLM_MODEL = "openai/gpt-oss-120b"
CHUNK_SIZE = 450  # characters
CHUNK_OVERLAP = 80
TOP_K = 3
MAX_ROUNDS = 2
MAX_DISTANCE = 1.5  # relevance threshold, tuned for OCR chunks
TEMPERATURE = 0
