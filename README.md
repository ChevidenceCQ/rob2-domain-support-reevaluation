# LLM-Assisted RoB 2 Domain-Support Re-evaluation

## Introduction

**Background.** Risk of Bias 2 (RoB 2) assessments commonly include
domain-level support text written by systematic-review authors. This repository
implements an LLM-assisted workflow that re-evaluates domain judgements from
that existing support text.

**Methods.** The workflow first segments each domain-support passage into
Domain-Level Reasoning Units (DLRUs). A second model then answers the applicable
RoB 2 signalling questions using only those DLRUs. Deterministic decision rules
convert the signalling-question answers into domain-level judgements.

**Scope.** This is not a de novo RoB 2 assessment system. It does not retrieve
evidence from full trial reports or independently construct an assessment from
the original publication. Ground truth is not required to generate or inspect
the re-evaluated RoB results.

The research workflow adds `NC` (`Non-classifiable`) to distinguish a signalling
question that is not addressed by the available domain-support text. If any
applicable signalling question is `NC`, the corresponding domain is reported as
`Non-classifiable`. This is a study-specific extension and is not a standard
RoB 2 response category.

## Repository contents

```text
.
├── configs/config.example.yaml
├── data/ground_truth.csv
├── domain_support_reeval/
├── performance_evaluation/
│   ├── compare_with_ground_truth.py
│   └── evaluate.py
├── scripts/
│   ├── step1_generate_dlru.py
│   └── step2_reevaluate_domain_support.py
└── requirements.txt
```

The repository contains no source articles, systematic-review text,
domain-support text, generated DLRUs, model responses, or experimental output
files.

## Configuration

The code uses OpenAI-compatible chat-completions endpoints. API keys are read
only from environment variables and are not stored in the YAML configuration.

```bash
export ROB_DLRU_API_KEY="YOUR_DLRU_API_KEY"
export ROB_JUDGE_API_KEY="YOUR_JUDGE_API_KEY"
```

Copy and edit the configuration template:

```bash
cp configs/config.example.yaml configs/config.yaml
```

The configuration defines the model identifiers, endpoint URLs, concurrency,
retry settings, input CSV path, and output directory. The two stages may use
different providers or the same provider.

## Installation

The release was validated with Python 3.13.3. Install the pinned dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

For exact manuscript-level reproducibility, record the run date, provider
endpoint, complete model identifier, and configuration file. Provider-managed
model aliases can change even when the local code and package versions remain
fixed.

## Input data

The private input CSV must contain one row per study-outcome pair and the
following columns:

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

`Effect measure` must be either `assignment` or `adherence`. A row may omit
support for domains that were not available, but it must contain at least one
non-empty domain-support field.

## Instructions

### Step 1: Generate DLRUs

```bash
python scripts/step1_generate_dlru.py \
  --config configs/config.yaml
```

This stage makes exactly one model request per available domain. It does not
perform DLRU quality scoring, secondary review, repair, merging, or
regeneration.

An explicit output path may be supplied:

```bash
python scripts/step1_generate_dlru.py \
  --config configs/config.yaml \
  --output outputs/dlru/my_dlru.json
```

### Step 2: Re-evaluate domain support

```bash
python scripts/step2_reevaluate_domain_support.py \
  --config configs/config.yaml \
  --dlru outputs/dlru/my_dlru.json
```

The resulting JSON contains the signalling-question answers, cited DLRU
identifiers, reasoning, confidence, domain judgements, token counts, and timing
information. This stage does not read the released ground-truth file.

## Optional performance evaluation

Performance evaluation is independent of the RoB re-evaluation workflow. Use
it only when predictions and a ground-truth file are both available.

```bash
python performance_evaluation/compare_with_ground_truth.py \
  user_results.csv \
  data/ground_truth.csv
```

Accepted prediction formats are:

- CSV with `Study,Outcome,D1,D2,D3,D4,D5`;
- re-evaluation JSON with a top-level `studies` list and D1-D5
  `domain_judgment` values.

The evaluator calculates D1-D5 and pooled accuracy, macro-F1, weighted-F1, and
micro-F1. It also writes `coverage.json`, which reports the matched, missing,
and extra study-outcome pairs used in the comparison.

The same functionality is available as a Python method:

```python
from pathlib import Path
from performance_evaluation import evaluate_against_ground_truth

evaluate_against_ground_truth(
    prediction_path=Path("user_results.csv"),
    ground_truth_path=Path("data/ground_truth.csv"),
    output_dir=Path("performance_results"),
    input_format="auto",
)
```

## Data availability

`data/ground_truth.csv` is the only released dataset. It contains 100
study-outcome identifiers, effect measures, D1-D5 labels, and overall labels.
It contains no domain-support text or participant-level information.

All source articles, systematic-review text, and domain-support passages are
excluded because redistribution may be restricted by copyright. Users must
supply their own domain-support CSV to run the re-evaluation workflow.

## Privacy and external API use

Both workflow stages send user-supplied text to the configured model endpoint.
Before running the code, users are responsible for confirming that they have
the right to process the text and that the selected provider's privacy, data
retention, and security terms are appropriate for their use case. API keys,
private inputs, logs, and outputs are excluded by `.gitignore`.

## RoB 2 attribution

RoB 2 signalling questions, elaborations, and decision logic are derived from
the Cochrane Risk of Bias 2 tool. RoB 2 remains the property of its respective
copyright holders. Users should consult the
[official RoB 2 website](https://www.riskofbias.info/welcome/rob-2-0-tool) for
the current tool, guidance, and terms of use.

## Disclaimer

This repository contains research code. It is not intended to replace
independent methodological review, expert judgement, or the official RoB 2
tool. Model-generated outputs may be incomplete or incorrect and should be
reviewed by qualified researchers before use in evidence synthesis or
publication.

## Citation

The associated manuscript has not yet been published. Citation information
will be added when a public preprint or journal article becomes available.
