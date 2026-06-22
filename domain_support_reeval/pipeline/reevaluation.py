"""Domain-support re-evaluation pipeline."""

from __future__ import annotations

import json
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

from domain_support_reeval.algorithm.judgment import (
    NON_CLASSIFIABLE_LABEL,
    rob2_domain_judgment,
    should_force_non_classifiable,
)
from domain_support_reeval.core.config import AppConfig, ModelConfig, RuntimeConfig
from domain_support_reeval.core.models import DLRU, TokenUsage
from domain_support_reeval.core.rob_questions import ROB_SIGNAL_QUESTIONS
from domain_support_reeval.core.rules import get_domain_rule_key
from domain_support_reeval.core.sq_answerer import SignallingQuestionEvaluator


def _sum_usage(items: List[TokenUsage]) -> TokenUsage:
    return TokenUsage(
        input_tokens=sum(item.input_tokens for item in items),
        output_tokens=sum(item.output_tokens for item in items),
        total_tokens=sum(item.total_tokens for item in items),
    )


class DomainSupportReevaluationPipeline:
    """Re-evaluate RoB 2 domains from existing support-derived DLRUs."""

    def __init__(
        self,
        api_key: str,
        model_config: ModelConfig,
        runtime_config: RuntimeConfig,
    ) -> None:
        self.model_config = model_config
        self.runtime_config = runtime_config
        self.evaluator = SignallingQuestionEvaluator(
            api_key=api_key,
            model_config=model_config,
            runtime_config=runtime_config,
        )

    @classmethod
    def from_config(cls, config: AppConfig) -> "DomainSupportReevaluationPipeline":
        """Create the pipeline from validated application configuration."""
        config.validate_reevaluation()
        return cls(
            api_key=config.judge_api_key(),
            model_config=config.judge,
            runtime_config=config.runtime,
        )

    def _evaluate_domain(
        self,
        study_index: int,
        study_name: str,
        outcome_name: str,
        effect_measure: str,
        domain_id: str,
        domain_data: Dict[str, Any],
    ) -> tuple[int, str, Dict[str, Any]]:
        raw_dlrus = domain_data.get("dlrus")
        if not isinstance(raw_dlrus, list) or not raw_dlrus:
            raise ValueError("A non-empty DLRU list is required")
        dlrus = [DLRU(**item) for item in raw_dlrus]
        if any(item.domain_id != domain_id for item in dlrus):
            raise ValueError(f"DLRU domain identifiers do not match {domain_id}")
        dlru_ids = [item.id for item in dlrus]
        if len(dlru_ids) != len(set(dlru_ids)):
            raise ValueError(f"Duplicate DLRU identifiers found in {domain_id}")
        if not str(domain_data.get("support_text", "")).strip():
            raise ValueError("The source domain-support text is required")
        question_key = get_domain_rule_key(domain_id, effect_measure)
        questions = ROB_SIGNAL_QUESTIONS.get(question_key)
        if not questions:
            raise ValueError(f"No signalling questions found for {question_key}")

        answers = self.evaluator.evaluate_domain(
            domain_id=domain_id,
            dlrus=dlrus,
            signal_questions=questions,
            effect_measure=effect_measure,
            outcome_name=outcome_name,
        )
        answer_payload = [item.model_dump() for item in answers]
        if should_force_non_classifiable(answer_payload):
            judgement = NON_CLASSIFIABLE_LABEL
        else:
            judgement = rob2_domain_judgment(
                domain=f"Domain {domain_id[1:]}",
                answers={item.sq_id: item.answer for item in answers},
                effect_type=effect_measure,
            )
        usage = _sum_usage([item.token_usage for item in answers])
        return (
            study_index,
            domain_id,
            {
                "domain_name": domain_data.get("domain_name", ""),
                "support_text": domain_data.get("support_text", ""),
                "dlrus": raw_dlrus,
                "sq_answers": answer_payload,
                "domain_judgment": judgement,
                "token_usage": usage.model_dump(),
                "evaluation_time_seconds": round(
                    sum(item.evaluation_time_seconds for item in answers), 3
                ),
            },
        )

    def reevaluate(
        self,
        dlru_path: str | Path,
        output_path: str | Path,
    ) -> Path:
        """Re-evaluate every domain in a DLRU artifact."""
        source = Path(dlru_path)
        payload = json.loads(source.read_text(encoding="utf-8"))
        studies = payload.get("studies")
        if not isinstance(studies, list) or not studies:
            raise ValueError(f"{source} must contain a non-empty 'studies' list")

        results = []
        seen = set()
        for study in studies:
            study_name = str(study.get("study", "")).strip()
            outcome_name = str(study.get("outcome", "")).strip()
            if not study_name or not outcome_name:
                raise ValueError(
                    "Every study must contain non-empty study and outcome values"
                )
            key = (study_name, outcome_name)
            if key in seen:
                raise ValueError(f"Duplicate study-outcome pair: {key!r}")
            seen.add(key)
            effect_measure = str(study.get("effect_measure", "")).strip().lower()
            if effect_measure not in {"assignment", "adherence"}:
                raise ValueError(
                    f"Invalid effect_measure for {key!r}: {effect_measure!r}"
                )
            results.append(
                {
                    "study": study_name,
                    "outcome": outcome_name,
                    "effect_measure": effect_measure,
                    "domains": {},
                }
            )
        started = time.monotonic()
        futures = {}
        with ThreadPoolExecutor(
            max_workers=self.runtime_config.max_workers
        ) as executor:
            for study_index, study in enumerate(studies):
                domains = study.get("domains")
                if not isinstance(domains, dict) or not domains:
                    raise ValueError(
                        f"No domains found for study {study.get('study', '')!r}"
                    )
                for domain_id, domain_data in domains.items():
                    if domain_id not in {"D1", "D2", "D3", "D4", "D5"}:
                        raise ValueError(
                            f"Unsupported domain identifier: {domain_id!r}"
                        )
                    future = executor.submit(
                        self._evaluate_domain,
                        study_index,
                        results[study_index]["study"],
                        results[study_index]["outcome"],
                        results[study_index]["effect_measure"],
                        domain_id,
                        domain_data,
                    )
                    futures[future] = (
                        study_index,
                        study.get("study", ""),
                        domain_id,
                    )

            for future in as_completed(futures):
                study_index, study_name, domain_id = futures[future]
                try:
                    _, _, domain_result = future.result()
                except Exception as exc:
                    raise RuntimeError(
                        f"Re-evaluation failed for study={study_name!r}, domain={domain_id}"
                    ) from exc
                results[study_index]["domains"][domain_id] = domain_result

        study_usages = []
        for study in results:
            study["domains"] = dict(sorted(study["domains"].items()))
            domain_usages = [
                TokenUsage(**domain["token_usage"])
                for domain in study["domains"].values()
            ]
            usage = _sum_usage(domain_usages)
            study["token_usage"] = usage.model_dump()
            study["evaluation_time_seconds"] = round(
                sum(
                    domain["evaluation_time_seconds"]
                    for domain in study["domains"].values()
                ),
                3,
            )
            study_usages.append(usage)

        total_usage = _sum_usage(study_usages)
        output = {
            "created_at": datetime.now(timezone.utc).isoformat(),
            "source_dlru_file": source.name,
            "dlru_model": payload.get("dlru_model", "unknown"),
            "judge_model": self.model_config.model,
            "studies": results,
            "token_usage": total_usage.model_dump(),
            "wall_time_seconds": round(time.monotonic() - started, 3),
        }
        target = Path(output_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        temporary = target.with_suffix(target.suffix + ".tmp")
        temporary.write_text(
            json.dumps(output, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        temporary.replace(target)
        return target
