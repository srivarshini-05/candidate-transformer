"""Command-line entry point for the Multi-Source Candidate Data Transformer.

A thin wrapper around :class:`~src.pipeline.CandidatePipeline`. It parses
command-line arguments, assembles the projection configuration from the
provided flags, runs the pipeline, and writes the result as formatted JSON.
It contains no business logic of its own.

Usage::

    python main.py --csv recruiter.csv \\
        --resumes resume1.pdf resume2.pdf \\
        --output outputs/output.json \\
        --include-confidence --include-provenance --omit-null
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from src.pipeline import CandidatePipeline


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Define and parse the command-line arguments."""
    parser = argparse.ArgumentParser(
        description=(
            "Transform multi-source candidate data into canonical, "
            "projected JSON profiles."
        )
    )
    parser.add_argument(
        "--csv", default=None, help="Path to a recruiter CSV (optional)."
    )
    parser.add_argument(
        "--resumes",
        nargs="*",
        default=[],
        help="Zero or more resume PDF paths.",
    )
    parser.add_argument(
        "--output", required=True, help="Path to write the JSON output."
    )
    parser.add_argument(
        "--include-confidence",
        action="store_true",
        help="Include confidence scores in projected values.",
    )
    parser.add_argument(
        "--include-provenance",
        action="store_true",
        help="Include provenance details in projected values.",
    )
    parser.add_argument(
        "--omit-null",
        action="store_true",
        help="Omit fields whose projected value is null or empty.",
    )
    return parser.parse_args(argv)


def _build_projection_config(args: argparse.Namespace) -> dict[str, Any]:
    """Assemble the projection configuration from parsed flags."""
    return {
        "include_confidence": args.include_confidence,
        "include_provenance": args.include_provenance,
        "omit_null_fields": args.omit_null,
    }


def _write_output(result: dict[str, Any], output_path: str) -> None:
    """Write the pipeline result as formatted JSON, creating parent dirs."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2)


def main(argv: list[str] | None = None) -> int:
    """Run the CLI: parse args, run the pipeline, write JSON.

    Returns:
        ``0`` on success, ``1`` if an unexpected exception occurs.
    """
    args = _parse_args(argv)
    try:
        config = _build_projection_config(args)
        result = CandidatePipeline().run(
            csv_path=args.csv,
            resume_paths=args.resumes,
            projection_config=config,
        )
        _write_output(result, args.output)
    except Exception as error:
        # Thin wrapper contract: any unexpected failure maps to exit code 1.
        # The message goes to stderr so stdout stays clean for tooling.
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())