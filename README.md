# Policy Assistant (Two-Agent RAG System)

Policy Assistant is a Retrieval-Augmented Generation (RAG) application that answers HR and leave policy questions strictly from a single PDF document (`data/leave_policy.pdf`). Instead of trusting a single LLM response, it uses **two AI agents**—an **Answerer** and a **Checker**—to verify every statement against the retrieved policy text before showing the final answer.

## Stack

- **Language:** Python 3.10+
- **Vector Database:** ChromaDB (`chroma_db/`)
- **Embeddings:** `sentence-transformers` (`all-MiniLM-L6-v2`)
- **LLM:** Groq (`openai/gpt-oss-120b` via `src/llm.py`)
- **Interfaces:** CLI (`src/main.py`) and Web UI (`src/web.py`)

## How It Works

1. **Ingest & Chunking (`src/ingest.py`):** Reads `data/leave_policy.pdf` page by page (never merging text across pages), splits each page into overlapping ~450-character chunks (80-character overlap), and detects section headings.
2. **Embeddings & Vector Store:** Converts each chunk into a vector embedding using `sentence-transformers` (`all-MiniLM-L6-v2`) and stores it in ChromaDB (`chroma_db/`) with `page` and `section` metadata.
3. **Retrieval (`src/retriever.py`):** Embeds the user's question and fetches the top 3 most similar chunks from ChromaDB. If the best match distance is above `MAX_DISTANCE = 1.2`, it stops early and reports that the topic is not covered.
4. **Agent 1 — Answerer (`src/answerer.py`):** Reads only those 3 chunks and writes a short, factual answer citing `[Page N]` or `[Page N, Section X]` after each statement (or replies `NOT_FOUND` if the answer is absent).
5. **Agent 2 — Checker (`src/checker.py`):** Audits every statement in the Answerer's draft against the exact same 3 chunks and returns structured JSON (`PASS` or `FAIL`). If anything is unsupported, it sends feedback and the Answerer revises (up to 2 rounds).
6. **Output:** Displays the agent conversation, the final verified answer with sources, and a clear not-covered message when the policy does not contain the answer.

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
