"""Optional comparison of user-supplied predictions with a ground-truth file."""

from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path
from typing import Dict, Iterable, List, Tuple


DOMAINS = ["D1", "D2", "D3", "D4", "D5"]
LABELS = [
    "Low risk of bias",
    "Some concerns",
    "High risk of bias",
    "Non-classifiable",
]
RecordKey = Tuple[str, str]
DomainLabels = Dict[str, str]


def normalize_label(value: str) -> str:
    """Normalize accepted label variants to the evaluation vocabulary."""
    raw = (value or "").strip()
    mapping = {
        "low risk": "Low risk of bias",
        "low risk of bias": "Low risk of bias",
        "some concerns": "Some concerns",
        "high risk": "High risk of bias",
        "high risk of bias": "High risk of bias",
        "non-classifiable": "Non-classifiable",
        "nonclassifiable": "Non-classifiable",
        "nc": "Non-classifiable",
    }
    return mapping.get(raw.lower(), raw)


def make_key(study: str, outcome: str) -> RecordKey:
    """Create the study-outcome identifier used for exact matching."""
    return study.strip(), outcome.strip()


def validate_labels(records: Dict[RecordKey, DomainLabels], source: Path) -> None:
    """Reject missing or unrecognized domain labels."""
    errors = []
    for key, domain_labels in records.items():
        for domain in DOMAINS:
            value = domain_labels.get(domain, "")
            if value not in LABELS:
                errors.append(f"{key!r} {domain}={value!r}")
    if errors:
        preview = "\n".join(errors[:10])
        raise ValueError(
            f"Invalid or missing labels in {source} ({len(errors)} cells):\n{preview}"
        )


def add_record(
    records: Dict[RecordKey, DomainLabels],
    key: RecordKey,
    labels: DomainLabels,
    source: Path,
) -> None:
    """Insert one record while rejecting blank or duplicate identifiers."""
    if not key[0] or not key[1]:
        raise ValueError(f"Blank Study or Outcome identifier in {source}: {key!r}")
    if key in records:
        raise ValueError(f"Duplicate Study/Outcome pair in {source}: {key!r}")
    records[key] = labels


def load_csv(path: Path) -> Dict[RecordKey, DomainLabels]:
    """Load predictions or ground truth from a wide CSV file."""
    records: Dict[RecordKey, DomainLabels] = {}
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        required = {"Study", "Outcome", *DOMAINS}
        missing = required - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"{path} is missing columns: {sorted(missing)}")
        for row in reader:
            add_record(
                records,
                make_key(row.get("Study", ""), row.get("Outcome", "")),
                {domain: normalize_label(row.get(domain, "")) for domain in DOMAINS},
                path,
            )
    validate_labels(records, path)
    return records


def load_pipeline_json(path: Path) -> Dict[RecordKey, DomainLabels]:
    """Load predictions from this repository's re-evaluation JSON format."""
    payload = json.loads(path.read_text(encoding="utf-8"))
    studies = payload.get("studies")
    if not isinstance(studies, list):
        raise ValueError(f"{path} must contain a top-level 'studies' list")

    records: Dict[RecordKey, DomainLabels] = {}
    for item in studies:
        domains = item.get("domains") or {}
        add_record(
            records,
            make_key(item.get("study", ""), item.get("outcome", "")),
            {
                domain: normalize_label(
                    (domains.get(domain) or {}).get("domain_judgment", "")
                )
                for domain in DOMAINS
            },
            path,
        )
    validate_labels(records, path)
    return records


def load_records(path: Path, input_format: str) -> Dict[RecordKey, DomainLabels]:
    """Load CSV or JSON records using explicit or inferred format."""
    selected = input_format
    if selected == "auto":
        selected = "json" if path.suffix.lower() == ".json" else "csv"
    if selected == "csv":
        return load_csv(path)
    if selected == "json":
        return load_pipeline_json(path)
    raise ValueError(f"Unsupported input format: {input_format}")


def calculate_metrics(y_true: List[str], y_pred: List[str]) -> Dict[str, float]:
    """Calculate accuracy, macro-F1, weighted-F1, and micro-F1."""
    if not y_true:
        raise ValueError("No matched labels are available for evaluation")

    accuracy = sum(t == p for t, p in zip(y_true, y_pred)) / len(y_true)
    f1_by_label: Dict[str, float] = {}
    support = Counter(y_true)
    total_tp = total_fp = total_fn = 0

    for label in LABELS:
        tp = sum(t == label and p == label for t, p in zip(y_true, y_pred))
        fp = sum(t != label and p == label for t, p in zip(y_true, y_pred))
        fn = sum(t == label and p != label for t, p in zip(y_true, y_pred))
        total_tp += tp
        total_fp += fp
        total_fn += fn
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        f1_by_label[label] = (
            2 * precision * recall / (precision + recall) if precision + recall else 0.0
        )

    macro_f1 = sum(f1_by_label.values()) / len(LABELS)
    weighted_f1 = sum(f1_by_label[label] * support[label] for label in LABELS) / len(
        y_true
    )
    micro_precision = total_tp / (total_tp + total_fp)
    micro_recall = total_tp / (total_tp + total_fn)
    micro_f1 = (
        2 * micro_precision * micro_recall / (micro_precision + micro_recall)
        if micro_precision + micro_recall
        else 0.0
    )
    return {
        "n": len(y_true),
        "accuracy": accuracy,
        "macro_f1": macro_f1,
        "weighted_f1": weighted_f1,
        "micro_f1": micro_f1,
    }


def coverage_report(
    ground_truth: Dict[RecordKey, DomainLabels],
    predictions: Dict[RecordKey, DomainLabels],
) -> Dict[str, object]:
    """Describe exact record coverage before metrics are calculated."""
    truth_keys = set(ground_truth)
    prediction_keys = set(predictions)
    missing = sorted(truth_keys - prediction_keys)
    extra = sorted(prediction_keys - truth_keys)
    matched = sorted(truth_keys & prediction_keys)
    return {
        "ground_truth_records": len(truth_keys),
        "prediction_records": len(prediction_keys),
        "matched_records": len(matched),
        "coverage": len(matched) / len(truth_keys) if truth_keys else 0.0,
        "missing_records": missing,
        "extra_records": extra,
        "matched_keys": matched,
    }


def build_metric_rows(
    ground_truth: Dict[RecordKey, DomainLabels],
    predictions: Dict[RecordKey, DomainLabels],
    matched_keys: Iterable[RecordKey],
) -> List[Dict[str, object]]:
    """Calculate per-domain and pooled metrics on the selected records."""
    keys = list(matched_keys)
    rows: List[Dict[str, object]] = []
    for scope in [*DOMAINS, "pooled"]:
        domains = DOMAINS if scope == "pooled" else [scope]
        y_true = [ground_truth[key][domain] for key in keys for domain in domains]
        y_pred = [predictions[key][domain] for key in keys for domain in domains]
        rows.append({"scope": scope, **calculate_metrics(y_true, y_pred)})
    return rows


def write_metrics(path: Path, rows: List[Dict[str, object]]) -> None:
    """Write metric rows as CSV."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = ["scope", "n", "accuracy", "macro_f1", "weighted_f1", "micro_f1"]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow(
                {
                    **row,
                    **{
                        name: f"{float(row[name]):.6f}"
                        for name in fields
                        if name not in {"scope", "n"}
                    },
                }
            )


def write_coverage(path: Path, report: Dict[str, object]) -> None:
    """Write coverage details without internal helper fields."""
    serializable = {
        key: value for key, value in report.items() if key != "matched_keys"
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(serializable, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def evaluate_against_ground_truth(
    prediction_path: Path,
    ground_truth_path: Path,
    output_dir: Path,
    input_format: str,
) -> Dict[str, Path]:
    """Compare predictions with available ground truth and report coverage."""
    ground_truth = load_csv(ground_truth_path)
    predictions = load_records(prediction_path, input_format)
    coverage = coverage_report(ground_truth, predictions)
    if not coverage["matched_keys"]:
        raise ValueError("No Study/Outcome records match the supplied ground truth")

    rows = build_metric_rows(
        ground_truth,
        predictions,
        coverage["matched_keys"],
    )
    metrics_path = output_dir / "metrics.csv"
    coverage_path = output_dir / "coverage.json"
    write_metrics(metrics_path, rows)
    write_coverage(coverage_path, coverage)

    return {
        "metrics": metrics_path,
        "coverage": coverage_path,
    }
