# Policy Assistant

A simple command-line RAG assistant that answers HR/leave policy questions from a single PDF and double-checks its own answers before showing them.

It uses two agents:
1. **Answerer** — pulls the top 3 relevant chunks from ChromaDB and writes a short cited answer.
2. **Checker** — verifies every statement against those exact same 3 chunks. If anything looks unsupported, it sends feedback and the Answerer revises (up to 2 rounds).

## How it works

```text
Question -> Retriever (Chroma, top 3) -> Answerer -> Checker
                                             ^          |
                                             |  FAIL +  |
                                             +-feedback-+  (max 2 rounds)
                                                        | PASS
                                                        v
                                              Final answer + sources
```

## Policy Document Used

- **Title:** Leave Policy
- **Publisher:** Rural Education And Child Health Society of India (REACH's)
- **URL:** https://www.reachsocietyngo.org
- **Length:** 7 pages (`data/leave_policy.pdf`)

## Setup

1. Create and activate a virtual environment:
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
2. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
3. Add your Groq API key:
   ```powershell
   copy .env.example .env
   ```
   Open `.env` and replace `your_key_here` with your `GROQ_API_KEY`.

## Running it

First, ingest the PDF into ChromaDB:
```powershell
python -m src.ingest
```

Then ask a question (or run without arguments for interactive mode):
```powershell
python -m src.main "What is the sick leave policy?"
```

## Why I built it this way

- **Per-page chunking (`CHUNK_SIZE = 450`, `CHUNK_OVERLAP = 80`):** I kept chunks within single pages so `[Page N]` citations never point to the wrong page.
- **Distance threshold (`MAX_DISTANCE = 1.2`):** Tested a few in-domain vs. off-topic queries with `all-MiniLM-L6-v2` and settled on `1.2`. Anything above that (like cricket or stock options) gets stopped before hitting the LLM.
- **Temperature `0`:** Keeps both agents focused and consistent.
- **JSON Checker:** Having the Checker return structured JSON (`PASS`/`FAIL` per statement) makes it easy to spot exactly which claim failed and why.
- **Single LLM wrapper (`src/llm.py`):** All model calls go through `call_llm()`, so switching from Groq to Gemini or Ollama only touches one file.

## Known Limitations

- The Checker is still an LLM, so it can occasionally be too strict or miss subtle wording.
- PDFs with complex tables don't always extract cleanly as plain text.
- `MAX_DISTANCE = 1.2` works well for this document, but another PDF might need a slightly different threshold.

## Sample Run

```text
=== QUESTION ===
What is the sick leave policy?

=== RETRIEVED CHUNKS ===
[Page 4 | Section 7. Holiday | distance=0.7000] d as leave  without pay, unless given valid reasons to the management.        3.  Sick  Leave   All staff have 8 days s...
[Page 3 | Section RURAL EDUCATION AND CHILD HEALTH SOCIETY OF INDIA | distance=0.7279] f  providing rest, recuperation of health and for fulfilling social obligations. This  provides for a healthy and effici...
[Page 4 | Section 7. Holiday | distance=0.9855] ce SL is exhausted, no salary can be drawn for the remaining period of sickness.   Intervening National / Festival / De...

=== AGENT CONVERSATION ===
[Answerer]
- All staff receive 8 days of sick leave each year [Page 4 | Section 7. Holiday].
- A medical certificate is required for sick leave exceeding 3 days [Page 4 | Section 7. Holiday].
- Sick leave can be accumulated up to a maximum of 60 days; any balance beyond that is not carried [Page 4 | Section 7. Holiday].
...

[Checker (Round 1/2)]
Verdict: FAIL
  ✔ All staff receive 8 days of sick leave each year [Page 4 | Section 7. Holiday].
  ✔ A medical certificate is required for sick leave exceeding 3 days [Page 4 | Section 7. Holiday].
  ✘ Sick leave can be accumulated up to a maximum of 60 days; any balance beyond that is not carried [Page 4 | Section 7. Holiday]. (The excerpt states a maximum of 60 days but does not explicitly say that any balance beyond 60 days is not carried forward.)
Feedback: Remove or rephrase the clause about balances beyond 60 days not being carried, as the policy does not state this explicitly.

[Answerer, revised (Round 1/2)]
- All staff have 8 days of sick leave annually [Page 4 | Section 7. Holiday].
- A medical certificate is required for sick leave exceeding 3 days [Page 4 | Section 7. Holiday].
- Sick leave can be accumulated up to a maximum of 60 days [Page 4 | Section 7. Holiday].
...

[Checker (Round 2/2)]
Verdict: PASS

=== FINAL ANSWER ===
- All staff have 8 days of sick leave annually [Page 4 | Section 7. Holiday].
- A medical certificate is required for sick leave exceeding 3 days [Page 4 | Section 7. Holiday].
- Sick leave can be accumulated up to a maximum of 60 days [Page 4 | Section 7. Holiday].
- Sick leave cannot be encashed [Page 4 | Section 7. Holiday].
- Once sick leave is exhausted, no salary is drawn for the remaining period of sickness [Page 4 | Section 7. Holiday].
- Unused sick leave remaining on 31 December is carried forward to the next year [Page 4 | Section 7. Holiday].
- Intervening national, festival, or declared holidays count as part of the leave [Page 4 | Section 7. Holiday].
- Employees must notify their HOD on the same day of sickness by phone [Page 4 | Section 7. Holiday].
- The leave policy applies to all permanent staff, and the leave year runs 1 January to 31 December [Page 3 | Section RURAL EDUCATION AND CHILD HEALTH SOCIETY OF INDIA].
Sources: Page 4, Page 3
Status: VERIFIED
```
