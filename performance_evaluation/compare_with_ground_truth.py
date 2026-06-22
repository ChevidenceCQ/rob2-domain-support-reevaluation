#!/usr/bin/env python3
"""Optionally compare user-supplied RoB predictions with ground truth."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


def main() -> int:
    from performance_evaluation.evaluate import evaluate_against_ground_truth

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("predictions", help="User result CSV or pipeline JSON")
    parser.add_argument("ground_truth", help="Ground-truth CSV")
    parser.add_argument("--format", choices=["auto", "csv", "json"], default="auto")
    parser.add_argument("--output-dir", default="performance_results")
    args = parser.parse_args()

    artifacts = evaluate_against_ground_truth(
        prediction_path=Path(args.predictions),
        ground_truth_path=Path(args.ground_truth),
        output_dir=Path(args.output_dir),
        input_format=args.format,
    )
    print(f"Metrics: {artifacts['metrics']}")
    print(f"Coverage report: {artifacts['coverage']}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, FileNotFoundError, json.JSONDecodeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(2)
