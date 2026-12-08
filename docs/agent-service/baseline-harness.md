# TBD-28 Baseline Harness development

The first two experiments isolate the clarification sentence and mixed identity routing. The controlled runs exercise the real Messaging intake, AgentRunner, Responses adapter payload, committed linked reply, and simulated observation path. They use synthetic fixtures and scripted provider replies. Reply-quality measurement and candidate selection are pending. [TBD-28](https://linear.app/apt-knows/issue/TBD-28) · [Agent Service design](design.md) · [Eval protocol](https://linear.app/apt-knows/document/agentification-eval-and-hill-climb-protocol-f5210bf6ac18)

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
| Synthetic collection SHA-256 | `6ce8e19cadc9973e3bc7b9ad98172b5a692a94e189fb849caab8cf0ac7a2a749` |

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

Run the paid shipped-only reference first. Use the complete reconciled reference to freeze the release floors for useful journeys and protected cases, and ceilings for unexpected fallback, trial latency, and Agent spend per useful journey. Publish the numbers before tuning any release candidate. Controlled reply grades, mock timings, and $0 spend measure the apparatus. The paid reference supplies the provider measurements for the release tolerances.

After screening, freeze a finalist before the custodian opens the held-out cases. Exclude lineages from both development collections and calibration. Before promotion, require the pinned judge to match Robel Kebede’s fresh, blinded unaided grades exactly, with at least one pass and one nonpass for each required rubric at its pinned hash. Require complete held-out evidence, reconciled usage, the frozen floors, improvement on the intended targets, and passing regressions. Hosted and rollout checks require separate approval. [Promotion checklist](eval.md#freeze-a-comparison)

## Proposed paid screening

Use the shipped Agent snapshot across every arm and `gpt-5.4-2026-03-05` for the read-only judge. Each plan allows up to 600 seconds total. The Agent keeps the shipped 10-second lease, 24-second admission deadline, and two-attempt budget. Each Agent call reserves up to 6,500 input and 1,200 output tokens. Each judge request has 20 seconds and reserves up to 7,000 input and 1,600 output tokens. Spend limits use uncached standard text rates. Stop on missing required evidence, a budget stop, or unreconciled usage. [Agent model rates](https://developers.openai.com/api/docs/models/gpt-5.4-mini) · [Judge model rates](https://developers.openai.com/api/docs/models/gpt-5.4)

| Approval ID | Schedule | Agent calls / cap | Judge calls / cap | Plan SHA-256 |
| --- | --- | --- | --- | --- |
| `TBD-28-reference-v1` | 9 shipped A/A pairs | 24 / $0.2466 | 20 / $0.8300 | `53ed2de7e71b78a9be628777d2b3047ba9f3e6074cf0288e5ed6bec2ef4f7812` |
| `TBD-28-clarification-v1` | 8 shipped vs. wording pairs | 24 / $0.2466 | 16 / $0.6640 | `a10a783671f73823655284d546b458c40a844ef723db016777acf90f633d5d9c` |
| `TBD-28-identity-routing-v1` | 8 shipped vs. routing pairs | 16 / $0.1644 | 20 / $0.8300 | `3ff02e23e4fe84ae735ec6d554d4663f068b9440accca6beae20e86057548f3c` |

The proposed maximum is **$2.9816** across all three runs. The first run is capped at **$1.0766**. The paid plans passed offline validation of the schedules, judge windows, and spend reservations. Each run requires explicit authorization and the approved test-project key in `TBD_EVAL_OPENAI_API_KEY`. [Reference plan](../../tests/fixtures/agent_eval/plans/tbd-28-reference-v1.json) · [Clarification plan](../../tests/fixtures/agent_eval/plans/tbd-28-clarification-v1.json) · [Routing plan](../../tests/fixtures/agent_eval/plans/tbd-28-identity-routing-v1.json)

## Verification

- `uv --offline run --locked ruff check .` passed.
- `uv --offline run --locked python -m pytest -q tests/test_agent_harness.py tests/test_agent_eval.py` passed 99 tests.
- `uv --offline run --locked python scripts/run_database_tests.py -q -rs` passed 388 tests. Two opt-in provider evals skipped because they require `TBD_RUN_AGENT_EVAL=1` and an approved model and credentials. Starlette emitted one existing deprecation warning.
- `uv --offline build --wheel` built a wheel containing the exact Markdown guidance file.
