"""Ingest a PDF policy document into ChromaDB with page and section metadata."""

import re
import chromadb
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer

from src.config import (
    CHROMA_DIR,
    CHUNK_OVERLAP,
    CHUNK_SIZE,
    COLLECTION_NAME,
    EMBED_MODEL,
    PDF_PATH,
)

SECTION_RE = re.compile(r"^(?:\d+(?:\.\d+)*\.?\s+\S+|[A-Z][A-Z0-9\s,&/-]{3,})$")


def _detect_section(text: str, current_section: str) -> str:
    """Return the last section-like heading found in text, or current_section."""
    section = current_section
    for line in text.splitlines():
        stripped = line.strip()
        if 3 <= len(stripped) <= 80 and SECTION_RE.match(stripped):
            section = stripped
    return section


def _split_page_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    """Split a single page's text into overlapping chunks, preferring sentence/paragraph boundaries."""
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    if not text:
        return []

    chunks: list[str] = []
    start = 0
    n = len(text)

    while start < n:
        end = min(start + chunk_size, n)
        if end < n:
            window = text[start:end]
            # Prefer paragraph break, then sentence end, then whitespace
            split_at = window.rfind("\n\n")
            if split_at < chunk_size // 2:
                split_at = max(window.rfind(". "), window.rfind(".\n"))
                if split_at != -1:
                    split_at += 1
            if split_at < chunk_size // 2:
                split_at = window.rfind(" ")
            if split_at > 0:
                end = start + split_at

        chunk = text[start:end].strip()
        if len(chunk) >= 40:
            chunks.append(chunk)

        if end >= n:
            break
        next_start = max(end - overlap, start + 1)
        if next_start > 0 and not text[next_start - 1].isspace():
            space_idx = text.find(" ", next_start)
            if space_idx != -1 and space_idx < end:
                next_start = space_idx + 1
        start = next_start

    return chunks


def ingest() -> None:
    """Read PDF_PATH page by page, chunk, embed, and store idempotently in ChromaDB."""
    reader = PdfReader(PDF_PATH)
    model = SentenceTransformer(EMBED_MODEL)
    client = chromadb.PersistentClient(path=CHROMA_DIR)

    try:
        client.delete_collection(name=COLLECTION_NAME)
    except Exception:
        pass
    collection = client.create_collection(name=COLLECTION_NAME)

    all_ids: list[str] = []
    all_docs: list[str] = []
    all_metas: list[dict] = []
    chunks_per_page: dict[int, int] = {}
    current_section = "N/A"

    ocr_engine = None
    pdfium_doc = None

    for page_num, page in enumerate(reader.pages, start=1):
        page_text = (page.extract_text() or "").strip()
        if not page_text:
            if ocr_engine is None:
                import numpy as np
                import pypdfium2 as pdfium
                from rapidocr_onnxruntime import RapidOCR

                ocr_engine = RapidOCR()
                pdfium_doc = pdfium.PdfDocument(PDF_PATH)
            bitmap = pdfium_doc[page_num - 1].render(scale=2)
            pil_img = bitmap.to_pil()
            result, _ = ocr_engine(np.array(pil_img))
            if result:
                page_text = "\n".join(line[1] for line in result)

        page_chunks = _split_page_text(page_text)
        chunks_per_page[page_num] = len(page_chunks)

        for idx, chunk_text in enumerate(page_chunks):
            current_section = _detect_section(chunk_text, current_section)
            all_ids.append(f"p{page_num}_c{idx}")
            all_docs.append(chunk_text)
            all_metas.append({"page": page_num, "section": current_section})

    if all_docs:
        embeddings = model.encode(all_docs).tolist()
        collection.add(
            ids=all_ids,
            documents=all_docs,
            embeddings=embeddings,
            metadatas=all_metas,
        )

    print(f"Pages: {len(reader.pages)}")
    print(f"Total chunks: {len(all_docs)}")
    print(f"Chunks per page: {chunks_per_page}")


if __name__ == "__main__":
    ingest()
