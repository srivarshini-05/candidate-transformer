"""FastAPI application setup.

Intentionally minimal: it constructs the app, enables CORS so the React
frontend can call it, and mounts the router. All endpoint logic lives in
``routes.py``.
"""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .routes import router

app = FastAPI(title="Candidate Transformer API", version="1.0.0")

# Allow the local React dev server (and previews) to call the API. Adjust the
# origins list for deployment as needed.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)