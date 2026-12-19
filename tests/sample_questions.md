# Sample Test Questions

These questions are designed for the ingested policy document (`data/leave_policy.pdf` — REACH NGO Leave Policy).

| Type | Question | Expected Result |
| --- | --- | --- |
| Answerable | What is the sick leave policy? | Correct sick leave rules and medical certificate requirement, cited `[Page N]`, status `VERIFIED` |
| Answerable, multi-chunk | How many casual leaves are allowed? | Correct casual leave allowance and conditions from relevant chunks, cited `[Page N]`, status `VERIFIED` |
| Revision trigger | Can unused leave be encashed? | Checker flags any unsupported claim if added, Answerer revises (max 2 rounds) or returns `NOT_FOUND` |
| Not in document | What is the company's stock option policy? | Clear `"This is not covered in the policy document."` message, status `NOT_FOUND` |
| Out of domain | Who won the cricket world cup? | Clear `"This is not covered in the policy document."` message, status `NOT_FOUND` |
