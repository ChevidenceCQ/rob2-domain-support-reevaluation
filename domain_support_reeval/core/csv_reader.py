"""Input validation for private domain-support CSV files."""

import csv
from pathlib import Path
from typing import Any, Dict, List

from domain_support_reeval.core.rob_domains import DOMAINS


class ROBCSVReader:
    """Read and validate study-level domain-support text."""

    def read_csv(self, csv_path: str | Path) -> List[Dict[str, Any]]:
        """Read a UTF-8 CSV with one row per study-outcome pair."""
        source = Path(csv_path)
        with source.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            required = {"Study", "Outcome", "Effect measure"}
            missing = required - set(reader.fieldnames or [])
            if missing:
                raise ValueError(f"{source} is missing columns: {sorted(missing)}")

            results = []
            seen = set()
            for row_number, row in enumerate(reader, start=2):
                study_name = (row.get("Study") or "").strip()
                outcome_name = (row.get("Outcome") or "").strip()
                if not study_name or not outcome_name:
                    raise ValueError(
                        f"{source}:{row_number} has a blank Study or Outcome"
                    )
                key = (study_name, outcome_name)
                if key in seen:
                    raise ValueError(
                        f"{source}:{row_number} duplicates Study/Outcome {key!r}"
                    )
                seen.add(key)

                effect_measure = (row.get("Effect measure") or "").strip().lower()
                if effect_measure not in {"assignment", "adherence"}:
                    raise ValueError(
                        f"{source}:{row_number} has invalid Effect measure "
                        f"{effect_measure!r}"
                    )

                supports = {}
                for index, domain_name in enumerate(DOMAINS, start=1):
                    column = f"Domain (support): {domain_name}"
                    support_text = (row.get(column) or "").strip()
                    if support_text:
                        supports[f"D{index}"] = {
                            "domain_name": domain_name,
                            "text": support_text,
                        }
                if not supports:
                    raise ValueError(
                        f"{source}:{row_number} contains no domain-support text"
                    )

                results.append(
                    {
                        "study": study_name,
                        "outcome": outcome_name,
                        "effect_measure": effect_measure,
                        "supports": supports,
                    }
                )
        return results
