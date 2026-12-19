# Policy Assistant (Two-Agent RAG System)

A Policy Assistant that answers HR and leave policy questions from a document and checks its own answers.

## Stack

- **Language:** Python 3.10+
- **Vector Database:** ChromaDB (`chroma_db/`)
- **Embeddings:** `sentence-transformers` (`all-MiniLM-L6-v2`)
- **LLM:** Groq (`openai/gpt-oss-120b` via `src/llm.py`)

## How It Works

1. **Ingest:** Splits the document into chunks, embeds them, and stores them in ChromaDB with page and section metadata.
2. **Agent 1 (Answerer):** Retrieves the 3 most relevant chunks and writes an answer that cites the page or section.
3. **Agent 2 (Checker):** Checks every statement in the answer against the same 3 chunks. If anything is unsupported, it sends feedback and the Answerer revises (at most 2 rounds).
4. **Output:** Prints the conversation between the two agents, then the final answer with its sources.
5. **Not in Document:** If the document does not contain the answer, it says so clearly without making one up.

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

## Output

<img width="1917" height="972" alt="image" src="https://github.com/user-attachments/assets/17ee9646-4b7b-49a3-bd80-4c7d1da31152" />
