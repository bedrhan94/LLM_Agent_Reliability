# RAPS — Reliability Assessment of Patch-generating LLM Software-repair agents

A research codebase for measuring the reliability of small open-weight LLM coding
agents on [SWE-bench Lite](https://github.com/princeton-nlp/SWE-bench). The project
evaluates multiple experimental conditions — autonomous, prompt-engineered,
interface-controlled, and human-in-the-loop — on a fixed 50-instance target set, and
proposes a **Provenance Reporting Taxonomy (PRT)** for reporting results from
multi-condition LLM repair evaluations in a way that is artifact-traceable and
not reducible to a single resolved-rate number.

This repository contains the experiment code, configuration files, extracted
patches, prediction files, and evaluation reports produced during the study.
Heavy raw artifacts (full agent trajectories, harness stdout logs) and the
manuscript text are intentionally **not** included here — see
[What is not included](#what-is-not-included) below.

## Research questions

| ID | Question |
|---|---|
| RQ1 | Resolved rate / failure modes for an autonomous baseline with no prompt engineering (A0) |
| RQ2 | Resolved rate / failure modes with a human-engineered single-shot prompt (A1) |
| RQ3 | Does the failure profile change for a code-specialized model under the same prompt and scaffold (A1b)? |
| RQ4 | What resolved rate is achievable under failure-guided human-in-the-loop repair (A2), and how should it be reported relative to model-only conditions? |
| RQ5 | What failure modes characterize each model-only condition, and what do they imply for scaffold/prompt design? |
| RQ6 | Is the "analysis paralysis" pattern observed in A1b attributable to model type or to the command-execution interface (A1c control)? |

## Experimental conditions

| Condition | Model | Interface | n | Purpose |
|---|---|---|---|---|
| A0 | qwen3:8b | tool-calling | 10 | Autonomous diagnostic baseline, no prompt engineering |
| A1 | qwen3:8b | tool-calling | 50 | Human-engineered single-shot prompt |
| A1b | qwen2.5-coder:7b | text-based | 50 | Code-specialized model, same prompt (confounded with interface) |
| A1c | qwen3:8b | text-based | 50 | Control: isolates model type from interface type |
| A2 | guided HITL | — | 50 | Failure-guided human-in-the-loop repair (reference upper bound, not a direct comparator) |

All conditions except A0 use the same 50-instance SWE-bench Lite target set,
spanning 12 repositories (Django, matplotlib, scikit-learn, SymPy, xarray,
sphinx-doc, pytest, pylint, requests, astropy, Flask, seaborn). Agents are run
via [mini-swe-agent](https://github.com/SWE-agent/mini-swe-agent) against
[Ollama](https://ollama.com)-served local models, with a 900-second per-instance
timeout. Evaluation uses the official
[SWE-bench](https://github.com/princeton-nlp/SWE-bench) Docker harness.

## Key results

| Condition | Resolved | Patches produced | Timeout rate |
|---|---|---|---|
| A0 | 0/10 (0%) | 2/10 (20%) | partial |
| A1 | 1/50 (2%) | 13/50 (26%) | 42/50 (84%) |
| A1 (replication) | 1/50 (2%) | 10/50 (20%) | — |
| A1b | 0/50 (0%) | 2/50 (4%) | 50/50 (100%) |
| A1b (replication) | 0/50 (0%) | 2/50 (4%) | 36/50 timeout + 14/50 early-abort |
| A1c (control) | 0/50 (0%) | 7/50 (14%) | 49/50 (98%) |
| A2 | 50/50 (100%) | 50/50 | — |

The A1c control (same text-based interface as A1b, same model as A1) shows
qwen3:8b producing patches at roughly 3.5× the rate of qwen2.5-coder:7b under
identical interface conditions — evidence more consistent with model type than
interface as the dominant driver of the "analysis paralysis" failure mode
observed in A1b, though the statistical power at n=50 is limited
(Fisher's exact p=0.16, ≈26% power at the observed effect size). A2 is a guided
human-in-the-loop condition and is reported as a separate, non-comparable
reference upper bound.

## Repository structure

```
configs/      Agent / model YAML configs for mini-swe-agent runs
tools/        Run scripts, patch extraction, prediction building, summarization
scripts/      Auxiliary analysis scripts
docs/         Codebooks (failure taxonomy, intervention typology) and checklists
data/         Dataset manifests and small samples
outputs/      Per-condition run artifacts: plans, tables, patches, predictions,
              evaluation reports, summaries (see below)
eval_reports/ SWE-bench harness root-level evaluation report JSON files
requirements.txt
```

Within `outputs/<experiment>/runs/`, each condition keeps:

```
patches/      Extracted unified-diff patch files (empty if no patch produced)
predictions/  SWE-bench harness prediction JSONL ({"instance_id", "model_name_or_path", "model_patch"})
meta/         Per-instance run status and analysis metadata
reports/      Per-instance SWE-bench evaluation reports
```

Full raw agent trajectories and harness stdout logs (`raw_logs/`, `raw_trajs/`)
are excluded from this repository (see below) but are reproducible by re-running
the scripts in `tools/` against the configs in `configs/`.

## What is not included

This repository is a code-and-results release, not a full data dump:

- **Manuscript text** is not included in this repository.
- **Raw agent trajectories and harness logs** (`raw_logs/`, `raw_trajs/`, `logs/`)
  are excluded — they are large (tens of megabytes per condition) and are fully
  reproducible from the configs and scripts provided. Patches, predictions, and
  evaluation reports (the artifacts needed to verify the reported numbers) are
  included.
- **The vendored SWE-bench harness clone** (`benchmarks/SWE-bench/`) is excluded;
  install it as a dependency instead (see Setup).
- **Cached copies of the public SWE-bench dataset** are excluded; they are
  fetched by `tools/01_download_datasets.py`.
- **Secrets** (`.env`, API keys) are never tracked.

## Setup

Requirements:

- Python 3.10+
- [Docker](https://www.docker.com/) — SWE-bench evaluation runs inside
  per-instance Docker images (`swebench/sweb.eval.x86_64.*`)
- [Ollama](https://ollama.com) running locally at `http://localhost:11434`
  with the target models pulled (e.g. `ollama pull qwen3:8b`,
  `ollama pull qwen2.5-coder:7b`)
- [mini-swe-agent](https://github.com/SWE-agent/mini-swe-agent) (`mini-extra` CLI)

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install mini-swe-agent swebench

cp .env.example .env   # fill in any API keys you need; never commit this file
python tools/01_download_datasets.py
```

## Reproducing a run

```bash
# Run a single instance under the human-engineered prompt condition
bash tools/run_human_prompt_one.sh <INSTANCE_ID>

# Extract the patch and build a SWE-bench prediction file from the trajectory
python tools/e3_extract_patch_and_prediction.py --instance <INSTANCE_ID> --batch batch_02 --model-tag qwen3_8b_general

# Evaluate a prediction file with the SWE-bench harness
python -m swebench.harness.run_evaluation \
  --dataset_name princeton-nlp/SWE-bench_Lite \
  --split test \
  --instance_ids <INSTANCE_ID> \
  --predictions_path path/to/predictions.jsonl \
  --max_workers 1 \
  --run_id my_run \
  --report_dir outputs/my_run_reports/<INSTANCE_ID> \
  --cache_level instance

# Roll up evaluation reports into a summary CSV
python tools/07_collect_eval_reports.py
```

`configs/*.yaml` controls the system prompt, model, and decoding parameters for
each condition. `model_kwargs.api_base` in each config must point to a running
Ollama instance.

## License

Licensed under the [Apache License 2.0](LICENSE). See [NOTICE](NOTICE) for
third-party component attributions.
