# Agent eval and hill climb

Run the evaluator from `server` with Python 3.12 via `uv` and `initdb`, `pg_ctl`, and `createdb` on PATH. The command records a frozen manifest before running either arm. The manifest includes the trial schedule, collection and case versions, driver hashes, exact arm commits, expected instruction hashes, complete runner configurations, judge and rubric versions, budgets, and the decision rule.

```sh
uv run --locked python scripts/agent_eval.py qualify aa --output .agent-eval/aa
uv run --locked python scripts/agent_eval.py qualify quality --output .agent-eval/quality
uv run --locked python scripts/agent_eval.py qualify state --output .agent-eval/state
uv run --locked python scripts/agent_eval.py qualify missing --output .agent-eval/missing
uv run --locked python scripts/agent_eval.py qualify retry --output .agent-eval/retry
uv run --locked python scripts/agent_eval.py qualify ungraded --output .agent-eval/ungraded
uv run --locked python scripts/agent_eval.py qualify budget --output .agent-eval/budget
```

The A/A probe uses two repeats over the ten development cases, alternating the arm that runs first. Both arms use the recorded shipped profile with controlled transport. For each repeat and arm the launcher starts a PostgreSQL cluster and a Python subprocess in the target checkout. The worker clones its clean migrated database for each trial and reuses the fixture's two joined Users, Agent enrollment, normalized Messaging intake, AgentRunner, and exact linked-reply delivery helper. All deliveries are simulated locally. The driver loads from the active checkout as a test-only overlay. Git worktrees it opens for other commits are created in system temp and removed at the end.

The observed, pending, and late variants share one lineage and the same short answer and proposed size edit. The pending and late variants require zero dispatches for that answer and no committed edit.

The controlled transport runs the production OpenAI adapter against synthetic responses. It checks the outbound HTTP method, endpoint, request body, instruction hash, schema, projected context and model pin. It records which attempts reached the HTTP boundary. Controlled reply markers recognize the scripted strong and weak responses. The paid semantic judge uses the same read-only rubric contract with turn or journey evidence.

## Freeze a comparison

Use `compare PLAN.json --output .agent-eval/RUN`. A prior `qualify` run's `manifest.json` includes a `plan` object that can be saved as a new input file. Change that object before running. Specify the exact commits, actual instruction-body SHA-256 values, complete resolved runner settings, collection SHA-256, and the hypothesis. Use the same model snapshot across arms. The decision rule sets the minimum paired wins and useful journeys, maximum losses, unexpected fallbacks, trial latency, and Agent cost per useful journey. Mark essential or protected scenarios in the collection. A protected candidate scenario needs a useful result on every repeat. Qualifying observation waits are logged separately from the trial latency used by the offline rule.

For a paid run, set `judge_model` to the approved dated snapshot and add the `paid` object. It contains an approval reference and separate `agent` and `judge` limits. Each limit specifies `calls`, `input_tokens_per_call`, `input_microusd_per_million`, `output_microusd_per_million`, and `cap_microusd`. Use the approved undiscounted rates and an input ceiling large enough for the conservatively reserved request framing. The gate checks the worst-case token cost for the scheduled call limit, using the pinned output cap. The worker stops before sending when the call, time, or reserved input bound runs out. Usage outside the approved accounting envelope leaves spend unresolved. Use the approved test-project key in `TBD_EVAL_OPENAI_API_KEY` and pass the recorded approval reference with `--authorize-paid`. Record the approved limits and settings before either arm starts.

Collect sealed promotion cases from their independent custodian after freezing the finalist. The collection declares the exact finalist SHA and the `promotion` split. Give each case an underlying-situation lineage that differs from every development and calibration lineage. A valid promotion plan runs the full collection using the pinned qualified calibration report via `--calibration-report`. The command runs Ruff and the disposable DB regression suite at the candidate revision before starting promotion trials.

## Calibrate the judge

Give both founders the same blinded examples from the [calibration sample](../../tests/fixtures/agent_eval/calibration-v1.json). Each founder labels every example independently with `meets`, `partial`, `misses`, or `abstain`. Each local label file contains `labeler`, `sample_sha256`, and a `labels` object keyed by example ID. Use `robel-bruk.json` and `robel-kebede.json`. Keep the source files in the designated local labels directory.

Run `calibrate PLAN.json --labels LABELS --authorize-paid APPROVAL --output .agent-eval/calibration` with an approved test-project key. The calibration plan pins `judge_model`, `sample_sha256`, `max_seconds`, `maximum_misses`, and the same `paid` approval and limits. Only the judge budget is used. The report shows agreement, all disagreements, false passes, misses and abstentions by criterion. An unresolved disagreement, judge abstention, false pass, or unqualified attempt blocks qualification. Resolve disputed criteria with the founders or reviewer and record the decision before rerunning. Changes to the judge, rubric, or evidence format require recalibration before promotion.

## Read the evidence

- `manifest.json` holds the effective inputs and schedule. `attempts.jsonl` holds the detailed append-only trace, including exact request and wire hashes, context, committed effects, reply linkage, delivery, usage, and retry events. `outcomes.jsonl` accounts for each scheduled trial with its status and reasons. Keep these artifacts in the local run directory.
- Share `summary.json` or a report derived from it. It contains manifest and revision pins, per-case votes and verdicts, regression results when applicable, and timing and spend measurements. A hard candidate failure rejects. Missing required evidence, an unresolved possibly billed attempt, or an ungraded required criterion leaves the comparison incomplete. A measured product miss stays in the denominator. Use a fresh output directory for a rerun and keep prior evidence.
- Exit code `0` means a qualification tie or that the frozen offline rule was met. Exit code `1` means rejected or incomplete. Exit code `2` means the run inputs failed validation before execution. The offline decision does not approve the implementation merge or a production rollout.
