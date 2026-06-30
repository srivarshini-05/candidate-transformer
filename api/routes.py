"""API routes for the Candidate Transformer.

Holds all endpoint logic. The ``/transform`` endpoint accepts a recruiter CSV
and any number of resume PDFs as multipart/form-data, writes them to a
temporary directory, calls the existing :class:`CandidatePipeline` exactly as
the CLI does, returns the pipeline's JSON output, and removes the temporary
files afterward.

No business logic is duplicated here: extraction, validation, merging, and
projection all happen inside the unchanged pipeline. The endpoint is stateless
— every request creates and tears down its own temporary directory and shares
nothing between requests except a single, reusable pipeline instance (the
pipeline holds no per-request state).
"""

from __future__ import annotations

import shutil
import tempfile
from pathlib import Path
from typing import Any

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

# Reuse the existing pipeline unchanged. Requires running from the project root
# so that the ``src`` package is importable (see run instructions).
from src.pipeline import CandidatePipeline

router = APIRouter()

# A single pipeline instance reused for every request. CandidatePipeline holds
# no per-request state — it only sequences stateless components — so sharing
# one instance is safe and avoids reconstructing it on each call.
pipeline: CandidatePipeline = CandidatePipeline()


def _build_projection_config(
    include_confidence: bool,
    include_provenance: bool,
    omit_null: bool,
) -> dict[str, Any]:
    """Build the projection config, mirroring the CLI's key mapping.

    The request field ``omit_null`` maps to the projection engine's
    ``omit_null_fields`` key, exactly as the CLI does.
    """
    return {
        "include_confidence": include_confidence,
        "include_provenance": include_provenance,
        "omit_null_fields": omit_null,
    }


async def _save_upload(upload: UploadFile, directory: Path) -> str:
    """Write one uploaded file into ``directory`` and return its path.

    Only the filename's basename is used so that path components in the
    upload cannot escape the temporary directory. The upload handle is always
    closed once its contents have been written.
    """
    safe_name: str = Path(upload.filename or "upload").name
    destination: Path = directory / safe_name
    try:
        with destination.open("wb") as handle:
            shutil.copyfileobj(upload.file, handle)
    finally:
        await upload.close()
    return str(destination)


async def _save_inputs(
    csv: UploadFile | None,
    resumes: list[UploadFile],
    directory: Path,
) -> tuple[str | None, list[str]]:
    """Save the CSV and resume uploads into ``directory``.

    Returns the CSV path (or ``None`` when no CSV was provided) and the list
    of saved resume paths, ready to pass to the pipeline.
    """
    csv_path: str | None = None
    if csv is not None and csv.filename:
        csv_path = await _save_upload(csv, directory)

    resume_paths: list[str] = []
    for resume in resumes:
        if resume is not None and resume.filename:
            resume_paths.append(await _save_upload(resume, directory))
    return csv_path, resume_paths


def _cleanup(directory: Path) -> None:
    """Remove a temporary directory and everything inside it."""
    shutil.rmtree(directory, ignore_errors=True)


@router.post("/transform")
async def transform(
    csv: UploadFile | None = File(default=None),
    resumes: list[UploadFile] = File(default=[]),
    include_confidence: bool = Form(default=False),
    include_provenance: bool = Form(default=False),
    omit_null: bool = Form(default=False),
) -> dict[str, Any]:
    """Transform uploaded candidate sources into canonical JSON.

    Accepts a recruiter CSV and zero or more resume PDFs as
    multipart/form-data, runs them through the existing pipeline, and returns
    its output unchanged: ``{"candidates": [...], "errors": [...]}``. Business
    validation problems appear in ``errors``; unexpected failures raise HTTP
    500. Temporary files are always removed before returning.
    """
    config: dict[str, Any] = _build_projection_config(
        include_confidence, include_provenance, omit_null
    )

    temp_dir: Path = Path(tempfile.mkdtemp(prefix="candidate_transform_"))
    try:
        csv_path, resume_paths = await _save_inputs(csv, resumes, temp_dir)

        try:
            result: dict[str, Any] = pipeline.run(
                csv_path=csv_path,
                resume_paths=resume_paths,
                projection_config=config,
            )
        except Exception as error:  # noqa: BLE001
            # The pipeline collects its own per-record validation errors and
            # does not raise for bad data; an exception here is an unexpected
            # failure and must surface as an HTTP 500.
            raise HTTPException(
                status_code=500,
                detail=f"Pipeline processing failed: {error}",
            ) from error

        return result
    finally:
        # Always remove the temporary files, even if processing failed.
        _cleanup(temp_dir)