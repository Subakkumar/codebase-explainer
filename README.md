# Codebase Explainer

Upload any codebase or paste a GitHub URL — get AI-generated architecture docs, file walkthroughs, design pattern analysis, and an onboarding guide.

## Features

- Upload zip or analyze GitHub repos
- AI-generated project overview in plain English
- Architecture explanation — layers, patterns, component interactions
- Key files table — what to read first and why
- File-by-file walkthrough
- Design patterns detection
- Step-by-step onboarding guide
- Tabbed explanation view
- Analysis history

## Tech Stack

- **Backend** — Python, Flask, SQLAlchemy, SQLite, AST parsing
- **AI** — Groq API (Llama 3.3 70B) — 6 separate AI calls
- **Frontend** — Vanilla JS, custom CSS

## Setup

1. Clone the repo
2. `python -m venv venv` → activate
3. `pip install -r requirements.txt`
4. Add `GROQ_API_KEY=your_key` to `.env`
5. `python app.py`
6. Open `http://localhost:5010`

## Screenshot

<img width="562" height="917" alt="Screenshot 2026-07-04 185323" src="https://github.com/user-attachments/assets/e72a333f-7592-41f4-9036-af21550d5fa5" />
<img width="1146" height="817" alt="Screenshot 2026-07-04 185305" src="https://github.com/user-attachments/assets/f036eeab-b6b7-4cbd-ac3c-85186f5149bd" />
<img width="907" height="897" alt="Screenshot 2026-07-04 185244" src="https://github.com/user-attachments/assets/f200bf68-d508-4ec0-b0fe-6568d6ee9069" />
<img width="902" height="673" alt="Screenshot 2026-07-04 185236" src="https://github.com/user-attachments/assets/80ec135e-f9e5-40bc-958d-400a6591a9cb" />
<img width="567" height="852" alt="Screenshot 2026-07-04 185254" src="https://github.com/user-attachments/assets/906a78fa-711b-4239-823b-36107b64aa47" />
<img width="937" height="662" alt="Screenshot 2026-07-04 185228" src="https://github.com/user-attachments/assets/072fc2cf-7dfc-4392-b9e3-bc4f25c1d19e" />
