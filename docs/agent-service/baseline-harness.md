# TBD-28 Baseline Harness development

The first two experiments isolate the clarification sentence and mixed identity routing. The controlled runs exercise the real Messaging intake, AgentRunner, Responses adapter payload, committed linked reply, and simulated observation path. They use synthetic fixtures and scripted provider replies. A complete paid reference and candidate selection are pending. [TBD-28](https://linear.app/apt-knows/issue/TBD-28) · [Agent Service design](design.md) · [Eval protocol](https://linear.app/apt-knows/document/agentification-eval-and-hill-climb-protocol-f5210bf6ac18)

## Pins

| Surface | Pin |
| --- | --- |
| Build base and merged evaluator | `5ccc863a51cb4a8baf939cc93d038f8c04411492` |
| Shipped behavior reference | `dcd9bc26a119ca311e56228fb3211f699e5541cd` |
| Shipped profile | `gpt-5.4-mini-2026-03-17`, `openai-responses-v1`, policy 17, context 11, schema 1, `store: false` |
| Shipped instructions SHA-256 | `dfc144268e1fc6d40dedc6af9f0b5f9f43a7ea1adb60ed5698edf6757f0fd171` |
| Markdown assembly with shipped instructions | `dd0c240ece7f00ed0974c3b1bcdf81df448cbf5c` |
| Clarification-only revision | `b94965a34c210f9c03efd5ad1c54cdecbf944577`, policy 18, instructions SHA-256 `06a40575b25bcc73740307f98d596929d142fd4e80c346fc09cb662c350a5b07` |
| Routing-only revision | `9a3c02cf48a2b15f6d4e514b6f522e7be27bbc32`, shipped instructions and profile |
| Pilot collection v2 SHA-256, used by the original experiments | `6ce8e19cadc9973e3bc7b9ad98172b5a692a94e189fb849caab8cf0ac7a2a749` |
| Pilot collection v3 SHA-256, used by the proposed reference | `81cc82ee89f80103c00fdefde1d71da6e13ab20df5670fd69b610e23acd93311` |

The shipped instructions render byte for byte from the Markdown guidance on identity, voice, conversation, memory, authority, and commerce. The clarification revision changes one sentence and its policy version. The routing revision restores the shipped sentence and policy version so both routing arms use identical instructions. [Guidance source](../../src/tbd_server/agent/policy.md) · [Synthetic collection](../../tests/fixtures/agent_eval/pilot-replay-v2.json)

## Controlled results

| Run | Paired result | Useful trials, reference → variant | Calls, Agent / judge | Frozen manifest SHA-256 |
| --- | --- | --- | --- | --- |
| Shipped A/A, nine cases, two repeats per arm | 18 ties | 10/18 → 10/18 | 36 / 40 | `d69adf0ad2bebe2712a9b5c0c6089362c5769397958a4d31906362d7451b7253` |
| Scoped clarification, four cases, two repeats per arm | 8 ties | 6/8 → 6/8 | 20 / 16 | `8449318aa1a095311e9aef522260fb01dad3a570ad29e9a576de07daba3691a0` |
| Mixed identity routing, four cases, two repeats per arm | 4 wins, 4 ties | 2/8 → 6/8 | 12 / 20 | `31e223a95d8956c36f09be0e4bc5a869b61913e030adbe3c0ce839d0b7081853` |

All pairs were complete, with zero hard failures, zero unexpected fallbacks, and $0 in provider spend. Full manifests, per-attempt request and wire hashes, projected context, linked replies, and state are under the ignored `.agent-eval/tbd-28/` directory. The first A/A collection used a shopping control that selected a local recipient question. That run is retained locally. The version 2 fixture uses a shopping request verified to dispatch.

### Shipped replay

- The name recall dispatch included the synthetic introduction and its observed acknowledgment. The scripted shopping intake reply committed and failed the recall rubric, even though the model received the eligible evidence.
- The introduction, identity plus price comparison, and identity after tone feedback returned the same local reply with zero dispatches. Each observed reply matched its committed inbound link. The tone feedback itself got a brief scripted acknowledgment.
- The commerce control chose the cheaper supplied option. The memory journey projected the saved size, committed the correction, then removed the preference and advanced both cutoffs on forget. Its next dispatch excluded the forgotten preference and pre-cutoff chat.

### Clarification wording

Replace the default intake sentence with “When there is no eligible brief and the current shopping request needs missing details, ask for the item, recipient, and missing detail together.” All 20 verified Agent requests matched their arm’s instruction hash at the HTTP boundary. The paired normalized contexts, scripted linked replies, and checked committed states matched across arms. The recall miss persisted in the scripted replay. The paid screening plan targets recall and greeting relevance with incomplete-shopping and supplied-option controls.

### Mixed identity routing

In the healthy Agent path, a distinct second request alongside identity reaches the model. Standalone identity and the existing local introduction path kept their local replies. Explicit model selection stays app-owned. In both repeats, the identity-plus-price and identity-after-feedback variants moved from zero dispatches to one verified dispatch for each full message. Each committed one exact observed linked reply and left the brief, standing preferences, and pause state alone. The four controlled wins show that the routed turns can deliver the scripted whole-message replies.

The tone-return projection included the aside and excluded the earlier tone feedback in both repeats. A short scripted reply can meet the rubric on that turn because the current message asks for brevity. Durable tone continuity requires a separate context experiment. The local introduction still omits the natural acknowledgment in this screen.

## Reference and release tolerances

The controlled reference sets the deterministic floors for development and promotion. Require complete trial evidence, zero hard failures, zero unexpected fallbacks, and a useful result in every repeat of the protected commerce controls. Preserve exact committed reply linkage, observed-question authority, and the memory and privacy regressions. The observed worst controlled reference trial was 724.36 ms across both arms, excluding simulated observation waits.

Use the complete reconciled paid shipped-only reference to freeze the release floors for useful journeys and protected cases, and ceilings for unexpected fallback, trial latency, and Agent spend per useful journey. Report shipped misses and A/A differences before freezing the numbers and tuning any release candidate.

After screening, freeze a finalist before the custodian opens the held-out cases. Exclude lineages from both development collections and calibration. Before promotion, require the pinned judge to match Robel Kebede’s fresh, blinded unaided grades exactly, with at least one pass and one nonpass for each required rubric at its pinned hash. Require complete held-out evidence, reconciled usage, the frozen floors, improvement on the intended targets, and passing regressions. Hosted and rollout checks require separate approval. [Promotion checklist](eval.md#freeze-a-comparison)

## First paid reference and citation repair

`TBD-28-reference-v1` settled all 18 trials. It recorded six ties, one loss, and two incomplete pairs. Each shipped arm produced two useful journeys. The arms recorded six and five unexpected fallbacks. Median trial latency was 1.26 s and 0.95 s, and worst trial latency was 3.86 s and 2.79 s, respectively. Spend reconciled at **$0.062742** across 18 Agent calls ($0.013968) and 20 judge calls ($0.048774), with zero unresolved charges. The original artifacts are preserved locally. Summary SHA-256 `4b891b9e04a7b5513ef11f2b8ba7bee4ca179e00014412900f9a4934a304c117`. [Original plan](../../tests/fixtures/agent_eval/plans/tbd-28-reference-v1.json)

| Shipped arm and journey window | Rejected citation | Allowed IDs |
| --- | --- | --- |
| A, memory lifecycle | `save\|correct\|forget` | `save`, `reuse`, `correct`, `forget`, `after`, `truth` |
| B, tone identity return | `feedback\|aside\|identity` | `feedback`, `aside`, `identity`, `truth` |
| B, memory lifecycle | `save\|correct\|forget\|after` | `save`, `reuse`, `correct`, `forget`, `after`, `truth` |

Every component was available in its grading window. Each entire response string failed the exact single-ID check. Judge `openai-responses-absolute-v3` constrains the response schema to the IDs from that request's window and keeps exact runtime validation. The turn-level regression also rejects a future turn ID that is legal in the journey window.

On `fb9829816536823de21f95410e4713447d713931`, the focused evaluator suite passed 39 tests and Ruff passed. The disposable PostgreSQL suite passed 394 tests with two opt-in paid evals skipped. Controlled shipped A/A returned `reference_complete` with nine ties, 18 graded trials, five useful trials per arm, and zero unexpected fallbacks. All 20 judge windows carried the exact scoped ID enum. Controlled manifest SHA-256 `518e37e412e2f18093096fa1da41de717d88b295dd609c114edf02c2ab8032a5`.

## Second paid reference and memory fixture repair

`TBD-28-reference-v2` returned `reject_hard_failure`, with eight ties and one incomplete pair. The `memory-lifecycle` B arm opened a valid brief at `reuse`. The fixture required no write and then expected the resulting brief to persist through the correction that correctly cleared it. The evaluator skipped observing the pending reuse reply. The forget observer next claimed that older reply, which invalidated the same trial before post-forget inference or journey grading. Offline replay of the paid proposal reproduced the exact assertion. The original artifacts are preserved locally. Summary SHA-256 `c32a76d65a7cd5d4560e7e56cd274a7efd860e40429cb0ac9ca11370dc47666b`. [Second reference plan](../../tests/fixtures/agent_eval/plans/tbd-28-reference-v2.json)

The second reference spent **$0.057892** across 17 Agent calls ($0.013151) and 19 judge calls ($0.044741), with zero unresolved charges.

`memory-lifecycle` v3 allows either reply-only or opening a `shoes` brief for `me` from the current comparison. The evaluator checks current-inbound provenance on the opening, fields, and any grounded options. The saved size of `8 wide` and its provenance must persist through reuse. Correction and forget explicitly require an empty brief and options, the expected preference values, and both cutoffs at the current inbound. The other eight cases are identical to collection v2. [Pilot collection v3](../../tests/fixtures/agent_eval/pilot-replay-v3.json)

On `67b203ebf807dff14921aa43de665a7049b3c4dd`, both allowed paths observed all four exact linked replies, then dispatched with no brief, preferences, or prior chat in post-forget context. The reply-only path met the lifecycle rubric. The captured paid v2 proposal opened the authorized brief and still missed the lifecycle rubric in controlled replay because its reply omitted the saved-size attribution. A test-only injection committed a brief for the wrong recipient in disposable PostgreSQL. `reuse:committed_brief` caught it before simulated delivery. Detailed proof stays under `.agent-eval/tbd-28/fixture-v3-proof/`.

The same revision produced nine complete controlled A/A ties over 18 trials, with zero unexpected fallbacks. The focused evaluator suite passed 49 tests, Ruff passed, and the disposable PostgreSQL suite passed 404 tests with two opt-in paid evals skipped. Controlled manifest SHA-256 `710c1cc3a9882a9d445a11f740bc36e7e07064f07572a0e546d04d1b61f0faca`.

## Proposed paid reference rerun

`TBD-28-reference-v3` uses the same nine cases and shipped Agent profile with `gpt-5.4-2026-03-05` for judge `openai-responses-absolute-v3`. Its `driver_sha256` pins the evaluator on both arms. `reference_complete` requires graded results and reconciled usage even when shipped replies miss or A/A votes differ. Release tolerances remain provisional pending a complete paid reference.

The plan allows up to 600 seconds total. The Agent keeps the shipped 10-second lease, 24-second admission deadline, and two-attempt budget. Each Agent call reserves up to 6,500 input and 1,200 output tokens. Each judge request has 20 seconds and reserves up to 7,000 input and 1,600 output tokens. Spend limits use uncached standard text rates. [Agent model rates](https://developers.openai.com/api/docs/models/gpt-5.4-mini) · [Judge model rates](https://developers.openai.com/api/docs/models/gpt-5.4)

| Approval ID | Schedule | Agent calls / cap | Judge calls / cap | Plan SHA-256 |
| --- | --- | --- | --- | --- |
| `TBD-28-reference-v3` | 9 shipped A/A pairs | 24 / $0.2466 | 20 / $0.8300 | `af13f192e2b60ade3db010180ac00c205cb5df60a4df498697709c9cdd6dad08` |

The proposed maximum is **$1.0766**. The revised plan passed offline validation of the schedule, judge windows, and spend reservations. The run requires separate authorization and the approved test-project key in `TBD_EVAL_OPENAI_API_KEY`. Re-pin the candidate comparison selected after the reference results are reported and the release tolerances are frozen. [Reference rerun plan](../../tests/fixtures/agent_eval/plans/tbd-28-reference-v3.json) · [Clarification plan](../../tests/fixtures/agent_eval/plans/tbd-28-clarification-v1.json) · [Routing plan](../../tests/fixtures/agent_eval/plans/tbd-28-identity-routing-v1.json)

## Verification

- `uv --offline run --locked ruff check .` passed.
- `uv --offline run --locked python -m pytest -q tests/test_agent_harness.py tests/test_agent_eval.py` passed 99 tests.
- `uv --offline run --locked python scripts/run_database_tests.py -q -rs` passed 388 tests. Two opt-in provider evals skipped because they require `TBD_RUN_AGENT_EVAL=1` and an approved model and credentials. Starlette emitted one existing deprecation warning.
- `uv --offline build --wheel` built a wheel containing the exact Markdown guidance file.
