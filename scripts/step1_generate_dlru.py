#!/usr/bin/env python3
"""Generate DLRUs once from an input CSV."""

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
    parser.add_argument("--output", default="")
    return parser.parse_args()


def main() -> int:
    from domain_support_reeval.core.config import AppConfig, resolve_project_path
    from domain_support_reeval.core.csv_reader import ROBCSVReader
    from domain_support_reeval.core.dlru_extractor import DLRUExtractor

    args = parse_args()
    config = AppConfig.from_yaml(resolve_project_path(PROJECT_ROOT, args.config))
    input_path = config.validate_dlru_generation(PROJECT_ROOT)
    output_dir = resolve_project_path(PROJECT_ROOT, config.paths.output_dir)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    output = (
        resolve_project_path(PROJECT_ROOT, args.output)
        if args.output
        else output_dir / "dlru" / f"dlru_{timestamp}.json"
    )
    studies = ROBCSVReader().read_csv(str(input_path))
    extractor = DLRUExtractor(
        api_key=config.dlru_api_key(),
        model_config=config.dlru,
        runtime_config=config.runtime,
    )
    result = extractor.extract(studies, output)
    print(result)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, FileNotFoundError, RuntimeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(2)
