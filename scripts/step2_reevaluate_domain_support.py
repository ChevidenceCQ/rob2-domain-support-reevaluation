#!/usr/bin/env python3
"""Run RoB 2 domain-support re-evaluation from an existing DLRU JSON file."""

from __future__ import annotations

import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="configs/config.yaml")
    parser.add_argument("--dlru", required=True)
    parser.add_argument("--output", default="")
    return parser.parse_args()


def main() -> int:
    from domain_support_reeval.core.config import AppConfig, resolve_project_path
    from domain_support_reeval.pipeline import DomainSupportReevaluationPipeline

    args = parse_args()
    config = AppConfig.from_yaml(resolve_project_path(PROJECT_ROOT, args.config))
    pipeline = DomainSupportReevaluationPipeline.from_config(config)
    dlru_path = resolve_project_path(PROJECT_ROOT, args.dlru)
    if not dlru_path.is_file():
        raise FileNotFoundError(f"DLRU file not found: {dlru_path}")
    output_dir = resolve_project_path(PROJECT_ROOT, config.paths.output_dir)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    output_path = (
        resolve_project_path(PROJECT_ROOT, args.output)
        if args.output
        else output_dir
        / "reevaluation"
        / f"domain_support_reevaluation_{timestamp}.json"
    )
    result = pipeline.reevaluate(dlru_path=dlru_path, output_path=output_path)
    print(result)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, FileNotFoundError, RuntimeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(2)
