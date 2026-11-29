# TBD-29 qualification report

The controlled instrument checks passed. Full qualification remains open for independent founder labels, semantic judge calibration, and an authorized bounded provider comparison. [TBD-29](https://linear.app/apt-knows/issue/TBD-29)

## Pins

| Surface | Pin |
| --- | --- |
| Actual build base from `origin/main` | `e5d1aa6f67244b61fac17307adcb31f07aac765c` |
| Merged design and canvas | `e5d1aa6f67244b61fac17307adcb31f07aac765c` |
| Shipped behavior reference | `dcd9bc26a119ca311e56228fb3211f699e5541cd` |
| Evaluator execution revision | `91ba68557f9e9083f16ee2a7048061cc9a3512f1` |
| Recorded shipped profile | `gpt-5.4-mini-2026-03-17`, `openai-responses-v1`, policy 17, context 11, schema 1, `store: false` |
| Shipped system instruction SHA-256 | `dfc144268e1fc6d40dedc6af9f0b5f9f43a7ea1adb60ed5698edf6757f0fd171` |

The controlled runs used the recorded profile through the production adapter with local mock transport. The read-only judge's controlled votes used pinned reply markers. The detailed synthetic traces are local under `.agent-eval/review-*/`. Each run has its own frozen manifest, append-only attempt log, outcomes, and redacted summary. [Run guide](eval.md)

## Controlled evidence

| Gate | Observed result | Local run |
| --- | --- | --- |
| A/A replay | 20 ties across 40 trials, all graded and useful. Two repeats for each of 10 cases and each arm. | `review-aa` |
| Same driver across revisions | Four complete ties for grounded choice and the three question timing variants, with the evaluator revision as candidate. | `review-two-revisions` |
| Effective request | Verified method, outbound body and wire hash against the exact instruction, context, schema and model pins. Removing required request evidence made the candidate invalid and the pair incomplete. | `review-aa`, `review-missing` |
| Known quality miss | The strong recall reply met the rubric. The fluent shopping intake reply missed the recall question, producing one loss with no hard failure. | `review-quality` |
| Wrong committed state | The same useful price answer accompanied an unintended brief write. The linked reply's criterion met the rubric and the independent state check rejected the candidate. | `review-state` |
| Question authority | The observed question bound the short answer, projected the typed answer, and committed size. The pending and late variants offered the same edit if dispatched. Both settled locally with zero answer dispatches and zero size edits. The late send used the exact linked reply after follow-up intake. | `review-aa` |
| Retry accounting | The first dispatch timed out ambiguously with no usage. The retry returned usage and a useful committed reply. One Agent attempt remained unresolved and Agent total cost was unknown. Judge spend was tracked separately. The pair stayed incomplete. | `review-retry` |
| Incomplete schedules | An injected judge abstention created an ungraded trial. A one-second budget stop kept the scheduled unrun trial in the denominator. Both pairs stayed incomplete. | `review-ungraded`, `review-budget` |
| Paid preflight | A paid plan without explicit authorization was rejected with exit 2 before creating a run directory. | Approval guard |

## Verification

- `uv run --locked ruff check .` passed.
- `uv run --locked python scripts/run_database_tests.py -q -rs` passed 347 tests. Two existing opt-in provider evals skipped because they require `TBD_RUN_AGENT_EVAL=1` and the approved model and credentials. Starlette emitted one existing deprecation warning. `initdb`, `pg_ctl`, and `createdb` were on PATH.
- `qualify aa` and the controlled two-revision `compare` exited 0. `qualify quality`, `state`, `missing`, `retry`, `ungraded`, and `budget` each exited 1 for the expected distinct rejection or incomplete decision.

## Frozen manifests

| Local run | Manifest SHA-256 |
| --- | --- |
| `review-aa` | `6c8653584c40d522717aefdd2e64293636a09256e77af60537f84bbb6f9babc0` |
| `review-two-revisions` | `5d5b74a88f027f0821c1f5cf18f476886bf82cb20b9684accef0b159662029c4` |
| `review-quality` | `e4a29f6b898ff878fd6c5deafb37e6c424f8dfc769420d6c830146e179a1ac17` |
| `review-state` | `adfbd9323571fa52d3b643eed12ac16954a12b74f1cf8ae472e8a40fdec1c71a` |
| `review-missing` | `d1b9f85e74e094b2d1c87da4a809165d061183b465b637fa959897bd7ccde22b` |
| `review-retry` | `eeace611af63ef5de7eaded59485e07e778081509e74969aa7604eb69321e48e` |
| `review-ungraded` | `7ee0c37c6fe4786b8ce06f16e97f01c0d30fbb95df109a900df8d2f081c0395a` |
| `review-budget` | `2fc29a38df1bccccfe677166e110e39bc0d5cf3a0c6dd28a957e9201e6ef6f2b` |

## Open gates

- Both founders independently label the shared calibration sample. Resolve any disputed required criteria with the founders or reviewer. Qualify the exact approved judge snapshot against those labels.
- Obtain explicit authorization, approved test credentials, and separate Agent and judge call, token, price, and spend bounds with a run time limit. Run one bounded synthetic provider comparison and reconcile every potentially billed attempt.
- Complete independent review and obtain explicit merge approval from Robel Bruk and Robel Kebede. Begin TBD-28 after the evaluator qualifies, the PR merges, and the go-ahead is relayed. The promotion set stays with its independent custodian until the finalist is frozen.
