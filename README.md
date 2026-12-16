# TruthLens

TruthLens is a knowledge-grounded RVITM help-desk demonstration. The Phase 2 application is in [`phase2/`](phase2/). It answers from a curated local Markdown knowledge base, exposes evidence and reasoning traces, and abstains when it cannot find a sufficiently matching fact.

## Run Phase 2

```powershell
cd phase2
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Open <http://127.0.0.1:8000>. The app uses no external AI or college API and needs no API key. Its local FastAPI routes connect the web page to the local Python app. After the packages are installed, questions are answered from `phase2/knowledge.md` without internet access.

## Files

- `phase2/`: Phase 2 code, static UI, cited knowledge base, and offline query set.
- `report_materials.md`: existing report draft; it will be revised to match the required class format when that format is provided.

## Evidence and accuracy

The knowledge base links to official RVITM pages. It contains only facts checked against those sources; information not present there should receive an abstention. College pages can change, so check sources before presenting. The supplied `D:\aiphase1` files were another offline copy, not an API-based implementation; Phase 1 comparison evidence is still needed. A finished PDF report has not been created yet.
