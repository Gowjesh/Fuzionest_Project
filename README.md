# Policy Assistant (Two-Agent RAG)

This is a small RAG app I built to answer HR and leave policy questions from `data/leave_policy.pdf`. Instead of letting one LLM answer and hoping it doesn't hallucinate, it uses **two agents**—an **Answerer** and a **Checker**—that talk to each other to verify every claim before showing the final answer.

## Tech Stack

- **Python 3.10+**
- **ChromaDB** (`chroma_db/`) for local vector storage
- **sentence-transformers** (`all-MiniLM-L6-v2`) for embeddings
- **Groq** (`openai/gpt-oss-120b` in `src/llm.py`) for the LLM
- **CLI & Web UI** (`src/main.py` and `src/web.py`)

## How It Works

1. **Chunking & Ingestion (`src/ingest.py`):** Reads `data/leave_policy.pdf` one page at a time (without merging across pages so page numbers stay accurate) and splits each page into ~450-character chunks with an 80-character overlap.
2. **Embeddings & Storage:** Turns each chunk into a vector using `all-MiniLM-L6-v2` and saves it in ChromaDB (`chroma_db/`) along with its `page` and `section` metadata.
3. **Retrieval (`src/retriever.py`):** Embeds your question and pulls the top 3 closest chunks from ChromaDB. If the best match is above `MAX_DISTANCE = 1.2`, it stops right there and tells you the topic isn't covered.
4. **Agent 1 — Answerer (`src/answerer.py`):** Looks at only those 3 chunks and drafts a short answer with `[Page N]` citations (or replies `NOT_FOUND` if the answer isn't there).
5. **Agent 2 — Checker (`src/checker.py`):** Checks every statement in the draft against the same 3 chunks and returns JSON (`PASS` or `FAIL`). If anything is unsupported, it sends feedback and the Answerer revises (up to 2 rounds).
6. **Output:** Shows the agent conversation, the final verified answer with sources, or a clear not-covered message.

## Document Source

- **Title:** Leave Policy
- **Publisher:** Rural Education And Child Health Society of India (REACH's)
- **URL:** https://www.reachsocietyngo.org
- **File:** `data/leave_policy.pdf` (7 pages)

## Setup

Open PowerShell/Terminal in the project folder and run these commands one by one:

**1. Create the virtual environment:**
```powershell
python -m venv venv
```

**2. Activate the virtual environment:**
```powershell
.\venv\Scripts\Activate.ps1
```

**3. Install dependencies:**
```powershell
pip install -r requirements.txt
```

**4. Create `.env` and add your `GROQ_API_KEY`:**
```powershell
copy .env.example .env
```
Open `.env` and replace `your_key_here` with your Groq API key.

## Run

**Step 1 — Ingest the PDF into ChromaDB:**
```powershell
python -m src.ingest
```

**Step 2 — Run the Web UI:**
```powershell
python -m src.web
```
Then open **http://127.0.0.1:8000** in your browser.

## Environment & Security

- `.env.example` provides the template for `GROQ_API_KEY`.
- `.env` (containing your API key), `chroma_db/`, `venv/`, and `__pycache__/` are listed in `.gitignore` so secrets are never committed.

## Output

<img width="1917" height="972" alt="image" src="https://github.com/user-attachments/assets/17ee9646-4b7b-49a3-bd80-4c7d1da31152" />
