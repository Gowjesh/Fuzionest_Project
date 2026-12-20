# Policy Assistant (Two-Agent RAG System)

Policy Assistant is a Retrieval-Augmented Generation (RAG) application that answers HR and leave policy questions strictly from a single PDF document (`data/leave_policy.pdf`). Instead of trusting a single LLM response, it uses **two AI agents**—an **Answerer** and a **Checker**—to verify every statement against the retrieved policy text before showing the final answer.

## Stack

- **Language:** Python 3.10+
- **Vector Database:** ChromaDB (`chroma_db/`)
- **Embeddings:** `sentence-transformers` (`all-MiniLM-L6-v2`)
- **LLM:** Groq (`openai/gpt-oss-120b` via `src/llm.py`)
- **Interfaces:** CLI (`src/main.py`) and Web UI (`src/web.py`)

## How It Works

1. **Ingest:** Splits `data/leave_policy.pdf` page by page into overlapping chunks, embeds them with `all-MiniLM-L6-v2`, and stores them in ChromaDB with `page` and `section` metadata.
2. **Agent 1 (Answerer):** Retrieves the top 3 most relevant chunks from ChromaDB and writes a short answer citing `[Page N]` or `[Page N, Section X]`.
3. **Agent 2 (Checker):** Audits every statement in the answer against those exact same 3 chunks. If any statement is unsupported, it sends feedback and the Answerer revises (up to 2 rounds).
4. **Output:** Displays the conversation between the two agents, followed by the final verified answer and its sources.
5. **Not in Document:** If the question is outside the policy (via the retriever distance threshold or the Answerer's `NOT_FOUND` rule), it says so clearly without making anything up.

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
