"""One-pass extraction of Domain-Level Reasoning Units."""

from __future__ import annotations

import json
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

from openai import OpenAI

from domain_support_reeval.core.config import ModelConfig, RuntimeConfig
from domain_support_reeval.core.models import DLRU


class DLRUExtractor:
    """Extract DLRUs with exactly one model request per domain."""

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

    @staticmethod
    def _prompt(domain_id: str, domain_name: str, support_text: str) -> str:
        return f"""Extract Domain-Level Reasoning Units (DLRUs) from this RoB 2 domain-support text.

Domain: {domain_id} - {domain_name}

Support text:
{support_text}

Instructions:
1. Split the text into independent, self-contained factual statements.
2. Each DLRU must be a complete grammatical sentence, not a fragment.
3. Preserve the source wording and meaning as closely as possible.
4. Do not add facts, interpret risk of bias, or answer signalling questions.
5. Keep contrast, cause-effect, and condition-conclusion structures together
   when splitting them would change or truncate their meaning.

Return JSON only:
{{
  "DLRU": [
    {{"text": "factual statement"}}
  ]
}}"""

    @staticmethod
    def _parse(text: str, domain_id: str) -> List[DLRU]:
        cleaned = re.sub(r"^```(?:json)?\s*", "", text.strip())
        cleaned = re.sub(r"\s*```$", "", cleaned)
        payload = json.loads(cleaned)
        items = payload.get("DLRU")
        if not isinstance(items, list) or not items:
            raise ValueError(
                f"{domain_id}: response must contain a non-empty DLRU list"
            )
        dlrus = []
        for index, item in enumerate(items, start=1):
            statement = item.get("text") if isinstance(item, dict) else None
            if not isinstance(statement, str) or not statement.strip():
                raise ValueError(f"{domain_id}: invalid DLRU at position {index}")
            dlrus.append(
                DLRU(
                    id=f"{domain_id}_{index:02d}",
                    text=statement.strip(),
                    domain_id=domain_id,
                )
            )
        return dlrus

    def _extract_domain(
        self,
        study_index: int,
        domain_id: str,
        domain_name: str,
        support_text: str,
    ) -> tuple[int, str, List[DLRU]]:
        kwargs = {
            "model": self.model_config.model,
            "messages": [
                {
                    "role": "system",
                    "content": "Return valid JSON and no additional text.",
                },
                {
                    "role": "user",
                    "content": self._prompt(domain_id, domain_name, support_text),
                },
            ],
            "temperature": 0,
            "max_tokens": self.model_config.max_tokens,
        }
        if self.model_config.extra_body:
            kwargs["extra_body"] = self.model_config.extra_body
        response = self.client.chat.completions.create(**kwargs)
        content = response.choices[0].message.content
        if not content:
            raise ValueError(f"{domain_id}: model returned an empty response")
        return study_index, domain_id, self._parse(content, domain_id)

    def extract(
        self,
        studies: List[Dict[str, Any]],
        output_path: str | Path,
    ) -> Path:
        """Extract all domains and write one DLRU JSON artifact."""
        if not studies:
            raise ValueError("The input CSV contains no studies")

        results = [
            {
                "study": study["study"],
                "outcome": study["outcome"],
                "effect_measure": study["effect_measure"],
                "domains": {},
            }
            for study in studies
        ]
        futures = {}
        with ThreadPoolExecutor(
            max_workers=self.runtime_config.max_workers
        ) as executor:
            for study_index, study in enumerate(studies):
                supports = study.get("supports", {})
                if not supports:
                    raise ValueError(
                        f"No domain-support text found for study {study['study']!r}"
                    )
                for domain_id, domain in supports.items():
                    future = executor.submit(
                        self._extract_domain,
                        study_index,
                        domain_id,
                        domain["domain_name"],
                        domain["text"],
                    )
                    futures[future] = (
                        study_index,
                        study["study"],
                        domain_id,
                        domain,
                    )

            for future in as_completed(futures):
                study_index, study_name, domain_id, domain = futures[future]
                try:
                    _, _, dlrus = future.result()
                except Exception as exc:
                    raise RuntimeError(
                        f"DLRU extraction failed for study={study_name!r}, domain={domain_id}"
                    ) from exc
                results[study_index]["domains"][domain_id] = {
                    "domain_name": domain["domain_name"],
                    "support_text": domain["text"],
                    "dlrus": [item.model_dump() for item in dlrus],
                }

        for study in results:
            study["domains"] = dict(sorted(study["domains"].items()))

        target = Path(output_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "created_at": datetime.now(timezone.utc).isoformat(),
            "dlru_model": self.model_config.model,
            "extraction_mode": "one_request_per_domain",
            "studies": results,
        }
        target.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return target
