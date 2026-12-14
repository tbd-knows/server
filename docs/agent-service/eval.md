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

The A/A probe uses two repeats over eleven development cases, alternating the arm that runs first. Both arms use the recorded shipped profile with controlled transport. For each repeat and arm the launcher starts a PostgreSQL cluster and a Python subprocess in the target checkout. The worker clones its clean migrated database for each trial and reuses the fixture's two joined Users, Agent enrollment, normalized Messaging intake, AgentRunner, and exact linked-reply delivery helper. All deliveries are simulated locally. The driver loads from the active checkout as a test-only overlay. Git worktrees it opens for other commits are created in system temp and removed at the end.

The observed, pending, and late variants share one lineage and the same short answer and proposed size edit. The pending and late variants require zero dispatches for that answer and no committed edit.

Steps declare an expected reply count of zero or one. The revocation case uses the existing Agent pilot fixture and the reapproval regression's post-intake route removal. It expects a committed revoked outcome, zero dispatches and zero linked replies. A missing expected reply is a product miss.

The controlled transport runs the production OpenAI adapter against synthetic responses. It checks the outbound HTTP method, endpoint, request body, instruction hash, schema, projected context and model pin. It records which attempts reached the HTTP boundary. Controlled reply markers and committed-state checks recognize scripted successes and misses. Both judges receive a separate request per evidence window. A turn request includes only its rubric cards, evidence through that turn, starting fixture facts, and facts disclosed through the turn. The full journey goal and later evidence appear in the journey request. Each `evidence_ref` must equal one ID in that request's schema enum, including `truth` for fixture facts. The runtime validates the original response against the same set.

## Freeze a comparison

Use `compare PLAN.json --output .agent-eval/RUN`. A version 2 `qualify` run's `manifest.json` includes a `plan` object that can be saved as a new input file. Change that object before running. Specify the exact commits, actual instruction-body SHA-256 values, complete resolved runner settings, collection SHA-256, and the hypothesis. Use the same model snapshot across arms. The decision rule sets the minimum paired wins and useful journeys, maximum losses, unexpected fallbacks, trial latency, and Agent cost per useful journey. Mark essential or protected scenarios in the collection. A protected candidate scenario needs a useful result on every repeat. Qualifying observation waits are logged separately from the trial latency used by the offline rule.

Use `purpose: "reference"` to measure identical arms with a pinned `driver_sha256` and no improvement targets. The driver pin hashes the map of evaluator file checksums. `reference_complete` means all scheduled results are graded with complete required evidence and reconciled spend. Product misses, fallbacks and A/A differences remain in the report. Candidate selection thresholds apply during screening and promotion.

For a paid run, set `judge_model` to the approved dated snapshot and add the `paid` object. It contains an approval reference and separate `agent` and `judge` limits. Each limit specifies `calls`, `input_tokens_per_call`, `input_microusd_per_million`, `output_microusd_per_million`, and `cap_microusd`. The judge call cap must cover every scheduled evidence window in both arms and all repeats. Use the approved undiscounted rates and an input ceiling large enough for the conservatively reserved request framing. The gate checks the worst-case token cost for the scheduled call limit, using the pinned output cap. The worker stops before sending when the call, time, or reserved input bound runs out. Usage outside the approved accounting envelope leaves spend unresolved. Use the approved test-project key in `TBD_EVAL_OPENAI_API_KEY` and pass the recorded approval reference with `--authorize-paid`. Record the approved limits and settings before either arm starts.

Collect sealed promotion cases from their independent custodian after freezing the finalist. The collection declares the exact finalist SHA and the `promotion` split. Give each case an underlying-situation lineage that differs from every development and calibration lineage. A valid promotion plan runs the full collection using the pinned qualified calibration report via `--calibration-report`. The command runs Ruff and the disposable DB regression suite at the candidate revision before starting promotion trials.

Freeze the intended improvement in the plan's `targets` list. Each target names a `case` and optionally its `criterion`. Promotion requires at least `rule.minimum_target_net_wins` wins minus losses on those targets, in addition to the overall thresholds and protected floors.

## Calibrate the judge

Robel Kebede labels all eight examples from the fresh blinded [calibration sample](../../tests/fixtures/agent_eval/calibration-v3.json) unaided. Use `meets`, `partial`, `misses`, or `abstain`. Keep the blinded numbers and fixture-ID mapping local. After collecting the verdicts, prepare `robel-kebede.json` with `labeler: "robel-kebede"`, `method: "unaided-human"`, `sample_sha256`, and a `labels` object keyed by fixture ID. The prior walkthrough is AI-assisted practice. Its verdicts and the new label file stay local.

Run `calibrate PLAN.json --labels LABELS --authorize-paid APPROVAL --output .agent-eval/calibration` with an approved test-project key. Use `--sample` for a pinned unaided sample that covers additional rubrics. The calibration plan pins `judge_model`, `sample_sha256`, `max_seconds`, `maximum_misses: 0`, and the same `paid` approval and limits. Only the judge budget is used. Before spending, the command checks label completeness, blocks abstentions and practice lineage, and requires one human pass and one human nonpass per rubric. The judge must match every verdict exactly and have complete attempt evidence. Coverage records agreement by stable rubric ID and a hash of the exact rubric text and scope kind. Promotion preflight requires a matching qualified hash for every required rubric.

A plan with `purpose: "ai-assisted-agreement"` can measure exact judge agreement on the original calibration-v2 sample and its AI-assisted practice verdicts. The report records `agreement_passed` and sets `qualified` to false. A paid screening plan with `assisted_agreement_plan_sha256` requires the matching passing report via `--agreement-report`, including matching rubric hashes for its cases. Promotion requires a qualified report from unaided calibration.

For the calibration-v2 recall follow-up, `recall_source_clarification: true` appends two rules to the effective recall rubric. A correct answer that omits required source attribution earns `partial` if that is its only defect. An explicit source claim contradicted by the evidence earns `misses`. The manifest records the effective rubric hashes alongside the original sample and label pins. A dependent screening comparison uses the clarified recall rubric.

## Read the evidence

- `manifest.json` holds the effective inputs and schedule. `attempts.jsonl` holds the detailed append-only trace, including exact request and wire hashes, context, committed effects, reply linkage, delivery, usage, and retry events. `outcomes.jsonl` accounts for each scheduled trial with its status and reasons. Keep these artifacts in the local run directory.
- If a trial ends without a terminal row, the driver recovers Agent and judge spend from their attempt IDs. A terminal append interrupted before its newline is saved byte-for-byte in a local `outcomes.jsonl.*.partial` artifact before the next writer runs. The summary lists those artifacts and marks the comparison incomplete. Malformed newline-terminated records fail validation. Completed charges remain in the known subtotals. A potentially billed request without a result leaves that role's total unresolved.
- Share `summary.json` or a report derived from it. It contains manifest and revision pins, per-case votes and verdicts, regression results when applicable, and timing and spend measurements. A hard candidate failure rejects. Missing required evidence, an unresolved possibly billed attempt, or an ungraded required criterion leaves the comparison incomplete. A measured product miss stays in the denominator. Use a fresh output directory for a rerun and keep prior evidence.
- Exit code `0` means a qualification tie, a complete reference, or that the frozen offline rule was met. Exit code `1` means rejected or incomplete. Exit code `2` means the run inputs failed validation before execution. The offline decision does not approve the implementation merge or a production rollout.
