"""Configuration constants for the Policy Assistant RAG system."""

PDF_PATH = "data/leave_policy.pdf"
CHROMA_DIR = "chroma_db"
COLLECTION_NAME = "policy"
EMBED_MODEL = "all-MiniLM-L6-v2"
LLM_MODEL = "openai/gpt-oss-120b"
CHUNK_SIZE = 450  # characters
CHUNK_OVERLAP = 80
TOP_K = 3
MAX_ROUNDS = 2
MAX_DISTANCE = 1.2  # relevance threshold, tuned during testing
TEMPERATURE = 0
