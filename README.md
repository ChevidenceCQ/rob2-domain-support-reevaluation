# LLM-Assisted RoB 2 Domain-Support Re-evaluation

This research project evaluates the consistency of RoB 2 domain judgements with their reported domain-support text. It uses an LLM to split the support text into Domain-Level Reasoning Units (DLRUs), then answers signalling questions from those units. Decision rules produce domain judgements that can be compared with reference labels.

The workflow adds `NC` (Non-classifiable) for questions not addressed by the available support. If an applicable question is `NC`, the domain is classified as Non-classifiable. `NC` is a study-specific category, not a standard RoB 2 response.

## Installation and configuration

The code was validated with Python 3.13.3 and uses OpenAI-compatible chat-completions endpoints.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp configs/config.example.yaml configs/config.yaml
export ROB_DLRU_API_KEY="YOUR_DLRU_API_KEY"
export ROB_JUDGE_API_KEY="YOUR_JUDGE_API_KEY"
```

Edit `configs/config.yaml` to set the input path, output directory, models, endpoints and runtime settings. The two stages can use different providers.

## Input

Provide a CSV with one row per study-outcome pair and these columns:

```text
Study
Outcome
Effect measure
Domain (support): Bias arising from the randomization process
Domain (support): Bias due to deviations from intended interventions
Domain (support): Bias due to missing outcome data
Domain (support): Bias in measurement of the outcome
Domain (support): Bias in selection of the reported result
```

`Effect measure` must be `assignment` or `adherence`. At least one domain-support field must be non-empty.

## Run

Generate DLRUs and re-evaluate domain support:

```bash
python scripts/step1_generate_dlru.py \
  --config configs/config.yaml \
  --output outputs/dlru/my_dlru.json

python scripts/step2_reevaluate_domain_support.py \
  --config configs/config.yaml \
  --dlru outputs/dlru/my_dlru.json
```

The output includes signalling-question answers, DLRU citations, reasoning, confidence, domain judgements, token counts and timing. Each question's prompt contains its allowed answer definitions. An answer outside the allowed range is retried up to three times; if it remains invalid, the workflow raises an error. Token counts include all attempts.

## Compare with reference labels

```bash
python performance_evaluation/compare_with_ground_truth.py \
  user_results.csv \
  data/ground_truth.csv
```

Predictions can be a CSV with `Study,Outcome,D1,D2,D3,D4,D5`, or a re-evaluation JSON file. The evaluation reports domain and pooled accuracy, macro-F1, weighted-F1 and micro-F1, along with matching coverage.

`data/ground_truth.csv` contains 100 study-outcome identifiers and reference labels. Domain-support text is not included; users must provide their own input. Both workflow stages send input text to the configured model endpoint.

## RoB 2 attribution

Signalling questions, elaborations and decision logic are derived from the [Cochrane RoB 2 tool](https://www.riskofbias.info/welcome/rob-2-0-tool).
