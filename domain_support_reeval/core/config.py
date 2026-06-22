"""Configuration loading for the public re-evaluation workflow."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Optional

import yaml


@dataclass(frozen=True)
class ModelConfig:
    """Configuration for an OpenAI-compatible chat-completions endpoint."""

    model: str
    base_url: Optional[str] = None
    max_tokens: int = 3000
    extra_body: Dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class RuntimeConfig:
    """Concurrency and request settings."""

    max_workers: int = 5
    request_timeout_seconds: float = 120.0
    max_retries: int = 3
    rpm_limit: Optional[int] = None


@dataclass(frozen=True)
class PathConfig:
    """Local input and output paths."""

    input_csv: str = "./inputs/domain_support.csv"
    output_dir: str = "./outputs"


@dataclass(frozen=True)
class AppConfig:
    """Complete configuration for DLRU generation and re-evaluation."""

    dlru: ModelConfig
    judge: ModelConfig
    runtime: RuntimeConfig = field(default_factory=RuntimeConfig)
    paths: PathConfig = field(default_factory=PathConfig)

    @classmethod
    def from_yaml(cls, path: str | Path) -> "AppConfig":
        """Load configuration from YAML."""
        source = Path(path)
        with source.open("r", encoding="utf-8") as handle:
            payload = yaml.safe_load(handle) or {}
        try:
            return cls(
                dlru=ModelConfig(**payload["dlru"]),
                judge=ModelConfig(**payload["judge"]),
                runtime=RuntimeConfig(**payload.get("runtime", {})),
                paths=PathConfig(**payload.get("paths", {})),
            )
        except (KeyError, TypeError) as exc:
            raise ValueError(f"Invalid configuration file: {source}") from exc

    @staticmethod
    def dlru_api_key() -> str:
        """Return the DLRU API key from the environment."""
        key = os.getenv("ROB_DLRU_API_KEY", "").strip()
        if not key:
            raise ValueError("ROB_DLRU_API_KEY is not set")
        return key

    @staticmethod
    def judge_api_key() -> str:
        """Return the judge API key from the environment."""
        key = os.getenv("ROB_JUDGE_API_KEY", "").strip()
        if not key:
            raise ValueError("ROB_JUDGE_API_KEY is not set")
        return key

    def validate_common(self) -> None:
        """Validate settings shared by both workflow stages."""
        if self.runtime.max_workers < 1:
            raise ValueError("runtime.max_workers must be at least 1")
        if self.runtime.request_timeout_seconds <= 0:
            raise ValueError("runtime.request_timeout_seconds must be positive")
        if self.runtime.max_retries < 1:
            raise ValueError("runtime.max_retries must be at least 1")
        if self.runtime.rpm_limit is not None and self.runtime.rpm_limit < 1:
            raise ValueError("runtime.rpm_limit must be at least 1")

    def validate_dlru_generation(self, project_root: Path) -> Path:
        """Validate DLRU-generation settings and return the input CSV path."""
        self.validate_common()
        self.dlru_api_key()
        input_path = resolve_project_path(project_root, self.paths.input_csv)
        if not input_path.is_file():
            raise FileNotFoundError(f"Domain-support CSV not found: {input_path}")
        return input_path

    def validate_reevaluation(self) -> None:
        """Validate settings needed for domain-support re-evaluation."""
        self.validate_common()
        self.judge_api_key()


def resolve_project_path(project_root: Path, raw_path: str | Path) -> Path:
    """Resolve a path relative to the repository root."""
    path = Path(raw_path).expanduser()
    return path if path.is_absolute() else (project_root / path).resolve()
