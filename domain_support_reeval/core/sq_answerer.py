"""Signalling-question evaluation using an OpenAI-compatible endpoint."""

from __future__ import annotations

import json
import re
import threading
import time
from collections import deque
from typing import Dict, List, Optional

from openai import OpenAI

from domain_support_reeval.core.config import ModelConfig, RuntimeConfig
from domain_support_reeval.core.models import DLRU, SQAnswer, TokenUsage
from domain_support_reeval.core.rob_elaborations import get_sq_elaboration
from domain_support_reeval.core.rules import get_sq_answer_range, get_sq_rule

ANSWER_DEFINITIONS = {
    "Y": "clear evidence supports yes",
    "PY": "evidence probably supports yes",
    "PN": "evidence probably supports no",
    "N": "clear evidence supports no",
    "NI": "the support explicitly states that information was absent or not reported",
    "NC": "the DLRUs do not address the question",
}


class RateLimiter:
    """Thread-safe rolling-window request limiter."""

    def __init__(self, rpm_limit: Optional[int]) -> None:
        self.limit = rpm_limit
        self.timestamps: deque[float] = deque()
        self.lock = threading.Lock()

    def wait(self) -> None:
        """Block until a request is permitted."""
        if not self.limit:
            return
        while True:
            with self.lock:
                now = time.monotonic()
                while self.timestamps and now - self.timestamps[0] >= 60:
                    self.timestamps.popleft()
                if len(self.timestamps) < self.limit:
                    self.timestamps.append(now)
                    return
                delay = max(0.01, 60 - (now - self.timestamps[0]))
            time.sleep(delay)


class SignallingQuestionEvaluator:
    """Answer applicable RoB 2 signalling questions from DLRUs."""

    def __init__(
        self,
        api_key: str,
        model_config: ModelConfig,
        runtime_config: RuntimeConfig,
    ) -> None:
        self.client = OpenAI(
            api_key=api_key,
            base_url=model_config.base_url,
            timeout=runtime_config.request_timeout_seconds,
        )
        self.model_config = model_config
        self.runtime_config = runtime_config
        self.rate_limiter = RateLimiter(runtime_config.rpm_limit)

    @staticmethod
    def _should_answer(
        domain_id: str,
        sq_id: str,
        previous_answers: Dict[str, SQAnswer],
        effect_measure: str,
    ) -> tuple[bool, str]:
        rule = get_sq_rule(domain_id, sq_id, effect_measure) or {}
        if not rule:
            raise ValueError(
                f"No applicability rule is defined for {domain_id} {sq_id}"
            )
        if rule.get("always_answer"):
            return True, "Always applicable"
        check = rule.get("check")
        if not callable(check):
            raise ValueError(f"Invalid applicability rule for {domain_id} {sq_id}")
        answers = {key: value.answer for key, value in previous_answers.items()}
        applies = bool(check(answers))
        return applies, str(rule.get("condition", "Conditional applicability"))

    @staticmethod
    def _parse_json(text: str) -> Dict:
        cleaned = re.sub(r"^```(?:json)?\s*", "", text.strip())
        cleaned = re.sub(r"\s*```$", "", cleaned)
        payload = json.loads(cleaned)
        if not isinstance(payload, dict):
            raise ValueError("The model response must be a JSON object")
        return payload

    @staticmethod
    def _token_usage(response) -> TokenUsage:
        usage = getattr(response, "usage", None)
        if usage is None:
            return TokenUsage()
        return TokenUsage(
            input_tokens=int(getattr(usage, "prompt_tokens", 0) or 0),
            output_tokens=int(getattr(usage, "completion_tokens", 0) or 0),
            total_tokens=int(getattr(usage, "total_tokens", 0) or 0),
        )

    @staticmethod
    def _build_prompt(
        sq_id: str,
        question: str,
        allowed_answers: List[str],
        dlrus: List[DLRU],
        domain_id: str,
        outcome_name: str,
        elaboration: str,
    ) -> str:
        question_text = (
            question[len(sq_id) :].strip() if question.startswith(sq_id) else question
        )
        evidence = "\n".join(f"[{item.id}] {item.text}" for item in dlrus)
        outcome = (
            f"\nOutcome being assessed: {outcome_name}\n"
            if domain_id in {"D3", "D4", "D5"} and outcome_name
            else ""
        )
        guidance = f"\nRoB 2 elaboration:\n{elaboration}\n" if elaboration else ""
        definitions = "\n".join(f"- {answer}: {ANSWER_DEFINITIONS[answer]}" for answer in allowed_answers)
        return f"""Answer one RoB 2 signalling question using only the supplied DLRUs.
{outcome}
Question: {sq_id} {question_text}
Allowed answers: {", ".join(allowed_answers)}
{guidance}
Evidence:
{evidence}

Answer definitions:
{definitions}

Requirements:
1. Do not use external knowledge or infer unreported facts.
2. Cite DLRU identifiers for Y, PY, PN, N, or NI.
3. Use an empty supporting_dlru_ids list for NC.
4. Keep the reasoning to one to three sentences.

Return JSON only:
{{
  "answer": "one allowed answer",
  "supporting_dlru_ids": [],
  "reasoning": "evidence-grounded explanation",
  "confidence": "high|medium|low"
}}"""

    def _request(self, prompt: str):
        last_error: Optional[Exception] = None
        for attempt in range(1, self.runtime_config.max_retries + 1):
            self.rate_limiter.wait()
            try:
                kwargs = {
                    "model": self.model_config.model,
                    "messages": [
                        {
                            "role": "system",
                            "content": "Return a valid JSON object and no additional text.",
                        },
                        {"role": "user", "content": prompt},
                    ],
                    "temperature": 0,
                    "max_tokens": self.model_config.max_tokens,
                }
                if self.model_config.extra_body:
                    kwargs["extra_body"] = self.model_config.extra_body
                return self.client.chat.completions.create(**kwargs)
            except Exception as exc:
                last_error = exc
                if attempt == self.runtime_config.max_retries:
                    break
                time.sleep(min(8.0, 0.8 * (2 ** (attempt - 1))))
        raise RuntimeError("Signalling-question request failed") from last_error

    def _answer_question(
        self,
        domain_id: str,
        sq_id: str,
        question: str,
        dlrus: List[DLRU],
        effect_measure: str,
        outcome_name: str,
    ) -> SQAnswer:
        allowed = get_sq_answer_range(domain_id, sq_id, effect_measure)
        prompt = self._build_prompt(
            sq_id=sq_id,
            question=question,
            allowed_answers=allowed,
            dlrus=dlrus,
            domain_id=domain_id,
            outcome_name=outcome_name,
            elaboration=get_sq_elaboration(domain_id, sq_id, effect_measure),
        )
        started = time.monotonic()
        usage = TokenUsage()
        for attempt in range(4):
            response = self._request(prompt)
            current_usage = self._token_usage(response)
            usage.input_tokens += current_usage.input_tokens
            usage.output_tokens += current_usage.output_tokens
            usage.total_tokens += current_usage.total_tokens
            content = response.choices[0].message.content
            if not content:
                raise ValueError(f"Empty response for {domain_id} {sq_id}")
            payload = self._parse_json(content)
            answer = str(payload.get("answer", "")).strip().upper()
            if answer in allowed:
                break
            if attempt == 3:
                raise ValueError(f"Invalid answer for {domain_id} {sq_id} after 3 retries: {answer!r}; allowed: {allowed}")
        confidence = str(payload.get("confidence", "")).strip().lower()
        if confidence not in {"high", "medium", "low"}:
            raise ValueError(
                f"Invalid confidence for {domain_id} {sq_id}: {confidence!r}"
            )
        supporting_ids = payload.get("supporting_dlru_ids", [])
        if not isinstance(supporting_ids, list) or not all(
            isinstance(item, str) for item in supporting_ids
        ):
            raise ValueError(f"Invalid supporting_dlru_ids for {domain_id} {sq_id}")
        known_ids = {item.id for item in dlrus}
        unknown_ids = sorted(set(supporting_ids) - known_ids)
        if unknown_ids:
            raise ValueError(
                f"Unknown DLRU identifiers for {domain_id} {sq_id}: {unknown_ids}"
            )
        if answer == "NC" and supporting_ids:
            raise ValueError(f"NC must not cite DLRUs for {domain_id} {sq_id}")
        if answer != "NC" and not supporting_ids:
            raise ValueError(
                f"{answer} must cite at least one DLRU for {domain_id} {sq_id}"
            )

        return SQAnswer(
            sq_id=sq_id,
            question=question,
            answer=answer,
            supporting_dlru_ids=supporting_ids,
            reasoning=str(payload.get("reasoning", "")).strip(),
            confidence=confidence,
            token_usage=usage,
            evaluation_time_seconds=round(time.monotonic() - started, 3),
        )

    @staticmethod
    def _not_applicable(sq_id: str, question: str, reason: str) -> SQAnswer:
        return SQAnswer(
            sq_id=sq_id,
            question=question,
            answer="NA",
            supporting_dlru_ids=[],
            reasoning=f"Not applicable: {reason}",
            confidence="high",
            is_applicable=False,
        )

    def evaluate_domain(
        self,
        domain_id: str,
        dlrus: List[DLRU],
        signal_questions: List[str],
        effect_measure: str,
        outcome_name: str,
    ) -> List[SQAnswer]:
        """Evaluate signalling questions in their prescribed order."""
        answers: Dict[str, SQAnswer] = {}
        for question in signal_questions:
            sq_id = question.split()[0]
            applicable, reason = self._should_answer(
                domain_id, sq_id, answers, effect_measure
            )
            answers[sq_id] = (
                self._answer_question(
                    domain_id=domain_id,
                    sq_id=sq_id,
                    question=question,
                    dlrus=dlrus,
                    effect_measure=effect_measure,
                    outcome_name=outcome_name,
                )
                if applicable
                else self._not_applicable(sq_id, question, reason)
            )
        return [answers[question.split()[0]] for question in signal_questions]
