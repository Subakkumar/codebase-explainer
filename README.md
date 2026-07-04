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