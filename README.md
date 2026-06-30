# Candidate Transformer

Transforms recruiter CSV exports and multiple resume PDFs into a unified candidate dataset. It extracts, validates, merges, and projects candidate information into configurable JSON with optional confidence scores and provenance metadata. Extraction is fully deterministic using parsing, regular expressions, and heuristics (no machine learning), so identical inputs always produce identical outputs.

## Tech Stack

- **Frontend:** React, Vite, CSS, React Icons, Fetch API
- **Backend:** FastAPI, Pydantic v2, Pandas, pdfplumber

## Run

### Backend

Run from the project root so the `src` package is importable:

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn api.app:app --reload
```

Runs at `http://localhost:8000` (interactive API docs at `/docs`).

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Runs at `http://localhost:5173`. Start the backend first—CORS is configured for this origin.

## Usage

1. Upload a recruiter CSV.
2. Upload one or more resume PDFs.
3. Choose the processing options (confidence, provenance, omit null fields).
4. Click **Transform Candidates**.
5. View the transformed candidate profiles.


## Author

**Srivarshini**
