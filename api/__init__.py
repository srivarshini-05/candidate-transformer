"""Thin FastAPI layer exposing the existing CandidatePipeline.

This package wraps the existing pipeline without modifying any of its logic.
It only converts uploaded files into the arguments the pipeline already
expects and returns the pipeline's own JSON output.
"""