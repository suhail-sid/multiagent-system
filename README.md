# AI/ML Engineer Assessment 2 - Multi-Agent Bug Investigation System

This repository implements **Assessment 2** as a standalone Python project.

It simulates an automated engineering assistant that:
1. Parses a bug report and logs.
2. Runs specialized agents in a deterministic workflow.
3. Generates and runs a minimal reproducible failing test.
4. Produces a structured JSON report with root-cause hypothesis and patch plan.

## Chosen Input Mode

This project uses **Option A (Recommended): Provided Mini-Repo**.

Included artifacts:
- `inputs/bug_report.json`
- `inputs/logs/application.log`
- `inputs/mini_repo/` (intentionally buggy sample code)

## Agents

- **Triage Agent**: Extracts symptoms, expected vs actual behavior, environment, and hypotheses.
- **Log Analyst Agent**: Uses search tools over logs, extracts stack traces/signatures, correlates evidence.
- **Reproduction Agent**: Generates a minimal failing pytest repro and executes it.
- **Fix Planner Agent**: Proposes root cause, patch approach, risks, and validation strategy.
- **Reviewer/Critic Agent**: Challenges assumptions and checks safety/minimality.

## Tooling Used Programmatically by Agents

- Ripgrep-based log/repo search (`rg` fallback to Python regex if unavailable)
- Stack trace extraction/parsing
- Test execution via `pytest` subprocess

All tool calls are logged in traces.

## Project Structure

```text
.
|-- run_assessment.py
|-- requirements.txt
|-- src/assessment2/
|   |-- agents/
|   |-- orchestrator.py
|   |-- tools.py
|   |-- tracing.py
|   `-- models.py
|-- inputs/
|   |-- bug_report.json
|   |-- logs/application.log
|   `-- mini_repo/
|       |-- src/order_service.py
|       `-- tests/test_order_service.py
|-- artifacts/                # generated repro + final output JSON
`-- traces/                   # run trace logs
```

## Setup

1. Create and activate a virtual environment (optional but recommended).
2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Run End-to-End

```bash
python run_assessment.py
```

Optional custom paths:

```bash
python run_assessment.py \
  --bug-report inputs/bug_report.json \
  --log-file inputs/logs/application.log \
  --repo-root inputs/mini_repo \
  --artifacts-dir artifacts \
  --trace-file traces/run_trace.log
```

## Expected Outputs

After a run:
- Generated minimal repro test:
  - `artifacts/generated_repro/test_repro_refund_bug.py`
- Final structured report:
  - `artifacts/final_report.json`
- Trace log:
  - `traces/run_trace.log`

The repro test is expected to fail consistently due to the intentionally introduced bug.

## How to Read Traces

Trace file (`traces/run_trace.log`) is JSONL-like entries with timestamp, source, and details:
- Agent start/end events
- Tool calls and key parameters
- Tool outputs (shortened)
- Final report write path

## Environment Variables

No secrets are required for this implementation.

## Demo Video Checklist

For the required short demo recording (no explanation needed), show:
1. Running `python run_assessment.py`
2. Failing minimal repro execution in console output
3. `artifacts/final_report.json` generated
