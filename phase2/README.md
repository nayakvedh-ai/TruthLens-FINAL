# TruthLens Phase 2

Offline, knowledge-grounded RVITM help-desk demo. The knowledge base is at `knowledge.md`; the browser UI is served from `static/index.html`.

## Requirements

- Python 3.10 or newer
- No external API key or account
- Internet is needed only to install the packages the first time; runtime answers are local

## Run on Windows PowerShell

From this `phase2` folder:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Open <http://127.0.0.1:8000>. Use `Ctrl+C` in PowerShell to stop the server. Calling the environment's Python directly avoids PowerShell script activation policy issues.

## Offline evaluation

```powershell
.\.venv\Scripts\python.exe run_tests.py
```

The demo asks ten queries, compares each result with its expected YES/NO/out-of-scope category, and prints the evidence returned for each. Chat history is stored in `chat.db` beside the app and is excluded from Git.

## Data and privacy

`knowledge.md` contains cited facts from official RVITM pages. Questions and answers remain on this computer. The app does not call a hosted model or third-party API. Its local HTTP routes are used only to connect the browser UI to the local app.
