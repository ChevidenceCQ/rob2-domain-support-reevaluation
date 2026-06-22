"""Validated data models used by the public workflow."""

from typing import List

from pydantic import BaseModel, Field


class DLRU(BaseModel):
    """A self-contained factual unit extracted from domain-support text."""

    id: str
    text: str
    domain_id: str


class TokenUsage(BaseModel):
    """Token counts reported by a model provider."""

    input_tokens: int = 0
    output_tokens: int = 0
    total_tokens: int = 0


class SQAnswer(BaseModel):
    """A validated answer to one RoB 2 signalling question."""

    sq_id: str
    question: str
    answer: str = Field(description="Y/PY/PN/N/NI/NA/NC")
    supporting_dlru_ids: List[str] = Field(default_factory=list)
    reasoning: str
    confidence: str = Field(description="high/medium/low")
    is_applicable: bool = True
    token_usage: TokenUsage = Field(default_factory=TokenUsage)
    evaluation_time_seconds: float = 0.0
