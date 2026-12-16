# TruthLens (FINAL)

TruthLens is an offline, knowledge-grounded help desk demo for RVITM. It uses a local Markdown knowledge base and a browser interface to answer questions, show matching evidence, and display forward and backward reasoning traces. It does not call external APIs.

## Requirements

- Python 3.10 or newer
- No API key or account is required

## Run locally

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
uvicorn main:app --host 127.0.0.1 --port 8000
```

Open <http://127.0.0.1:8000>. The API documentation is at <http://127.0.0.1:8000/docs>.

## Knowledge base

The app reads `knowledge.md` on each question. The included RVITM entries are marked as sample data; verify them against authoritative college sources and add citations before relying on them. Replace them with current, sourced facts for any real deployment.

## Demo queries

`test_set.csv` contains sample questions. Run `python run_tests.py` from the repository root to print the offline answers and proof results.

Chat history and feedback are stored in a local SQLite database (`chat.db`), which is excluded from Git.
