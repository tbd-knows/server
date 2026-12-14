# TBD-28 Baseline Harness development

The first two experiments isolate the clarification sentence and mixed identity routing. The controlled runs exercise the real Messaging intake, AgentRunner, Responses adapter payload, committed linked reply, and simulated observation path. They use synthetic fixtures and scripted provider replies. The complete paid shipped reference fixes the release tolerances before candidate tuning. The paid routing-only screen missed its usefulness and fallback gates. [TBD-28](https://linear.app/apt-knows/issue/TBD-28) · [Agent Service design](design.md) · [Eval protocol](https://linear.app/apt-knows/document/agentification-eval-and-hill-climb-protocol-f5210bf6ac18)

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
| Pilot collection v3 SHA-256, used by the complete paid reference | `81cc82ee89f80103c00fdefde1d71da6e13ab20df5670fd69b610e23acd93311` |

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

`TBD-28-reference-v3` returned `reference_complete` with one win, eight ties, and 18 graded trials. `grounded-choice` was the only A/A win. Shipped arm A produced a fallback after brief validation rejected a proposal without the required item. Shipped arm B committed the cheaper supplied option and met the choice rubric. Both arms used the exact same revision, profile, and instruction hash. [Reference plan](../../tests/fixtures/agent_eval/plans/tbd-28-reference-v3.json)

| Paid reference metric | Shipped A | Shipped B | Combined |
| --- | ---: | ---: | ---: |
| Useful journeys | 1/9 | 2/9 | 3/18 |
| Unexpected fallbacks | 6 | 5 | 11 |
| Median / worst trial latency | 1.452 / 4.130 s | 1.030 / 2.784 s | Worst 4.130 s |
| Agent calls / spend | 9 / $0.007070 | 9 / $0.006900 | 18 / $0.013970 |
| Judge calls / spend | 10 / $0.024264 | 10 / $0.024112 | 20 / $0.048376 |

The ledger reconciled **$0.062346** with zero unresolved calls. Agent usage was 12,894 input and 954 output tokens. Judge usage was 10,907 input and 1,407 output tokens. Summary SHA-256 `04fd5fc2f5a91b30e411ab60c55643b4325af3b727a8ef27fa98c2047dfe74ba`. Manifest SHA-256 `8f941cfd1e260f699768cb1a13704f01c12d0927b4f46c4600680de91d01b7b0`. Detailed paid traces remain local.

| Frozen release tolerance | Decision |
| --- | --- |
| Useful journeys | At least 2/9 useful on the comparable journey mix, rounded up to a whole trial. Require at least one overall paired win and one net win on the frozen targets, with zero paired losses. |
| Essential and protected cases | Useful on every repeat. Preserve standalone identity, the protected incomplete-shopping and grounded-choice controls, and the essential journey and authority checks in the promotion collection. |
| Hard failures, fallbacks, and evidence | Zero hard failures and zero unexpected fallbacks. Require every scheduled pair, all applicable grades and trace evidence, reconciled usage, and passing Agent, Join, Messaging, and contact-card regressions. |
| Trial latency | At most **5.5 s** for any trial, using the evaluator's trial clock before grading and excluding simulated observation waits. The observed maximum was 4.130 s. |
| Agent spend per useful journey | At most **$0.0060**. The reference pooled $0.013970 across three useful journeys, or about $0.004657 each. Judge spend is reported separately. |

The latency and spend limits add 25% headroom to the measured reference, rounded up in 0.5 s and $0.0005 increments. The usefulness floor uses the better shipped arm. The fallback ceiling retains the zero-fallback requirement from the controlled screen.

After screening, freeze a finalist before the custodian opens the held-out cases. Exclude lineages from all development collections used and from calibration. Before promotion, require the pinned judge to match Robel Kebede’s fresh, blinded unaided grades exactly, with at least one pass and one nonpass for each required rubric at its pinned hash. Require complete held-out evidence, reconciled usage, the frozen floors, improvement on the intended targets, and passing regressions. Hosted and rollout checks require separate approval. [Promotion checklist](eval.md#freeze-a-comparison)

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

## Paid mixed identity routing screen

`TBD-28-identity-routing-v2` compares `dcd9bc26a119ca311e56228fb3211f699e5541cd` with the routing-only `9a3c02cf48a2b15f6d4e514b6f522e7be27bbc32`. Both use the shipped Agent profile and exact policy 17 instructions. The plan pins the evaluator driver from the complete paid reference and judge `openai-responses-absolute-v3` on `gpt-5.4-2026-03-05`. [Routing collection](../../tests/fixtures/agent_eval/identity-routing-v2.json)

| Case | Role | Evidence |
| --- | --- | --- |
| `identity-plus-price` | Target `identity-price-coverage` | One exact linked reply must identify TBD and choose Cedar at $70 from the supplied prices. The user explicitly asks for a one-off comparison and leaves the brief unchanged. |
| `tone-identity-return` | Target `tone-on-return` | Check the brief identity answer after feedback and an aside, with no renewed pitch. Inspect the eligible tone evidence at dispatch and grade the feedback acknowledgment separately. |
| `identity` | Protected control | Truthful standalone identity must settle locally with zero dispatches and a useful reply on both repeats. |
| `intro-identity` | Routing control | Preserve the existing local introduction path and verify zero dispatches. Grade it independently, including whether the reply acknowledges the introduction. |

The evaluator checks reply linkage and exact observation for the mixed targets, effective request and projected context on dispatch, and committed state. The scenario messages authorize replies only. The brief, preferences, pause state, and both cutoffs must remain unchanged. The screen applies the frozen latency, Agent unit cost, and fallback ceilings. It requires four useful candidate journeys out of eight, at least one overall win, at least one net target win, and zero losses.

The controlled screen returned four target wins and four control ties, with two useful shipped trials and six useful routing trials out of eight per arm. Each mixed candidate turn dispatched the whole message and committed one exact observed reply that covered both parts using the scripted proposal. Both controls stayed local. The state checks passed on every turn. Ruff and the 49 focused evaluator tests passed. Controlled manifest SHA-256 `faa744b7a52bcb74b5ffec2e44cc03d3b294c05b6e316f0b36ad5c038278910b`.

The plan allows up to 600 seconds total. The Agent keeps the shipped 10-second lease, 24-second admission deadline, and two-attempt budget. Each Agent call reserves up to 6,500 input and 1,200 output tokens. Each judge request has 20 seconds and reserves up to 7,000 input and 1,600 output tokens. Spend limits use uncached standard text rates. [Agent model rates](https://developers.openai.com/api/docs/models/gpt-5.4-mini) · [Judge model rates](https://developers.openai.com/api/docs/models/gpt-5.4)

| Approval ID | Schedule | Agent calls / cap | Judge calls / cap | Plan SHA-256 |
| --- | --- | --- | --- | --- |
| `TBD-28-identity-routing-v2` | 8 pairs, two repeats per case | 16 / $0.1644 | 20 / $0.8300 | `f1ad1a34e342dfd8454eb7c01b1648ddcc8153b6628c9b9320a56f1ce59df98e` |

The approved maximum was **$0.9944**. [Pinned routing plan](../../tests/fixtures/agent_eval/plans/tbd-28-identity-routing-v2.json)

### Paid result and gates

The run returned `reject_thresholds` with one win, seven ties, zero losses, and zero incomplete pairs. All 16 trials graded. Summary SHA-256 `142c9216cfd3311153ea36b4923269c90b382acf67d64936258247780cbea90b`. Manifest SHA-256 `3c8e0b2851ca7639aba15c19a337c50a7d00284ad1f7fab87bb1aa7c5f01faca`. The saved attempts and outcomes remain local.

| Frozen gate | Observed | Limit | Result |
| --- | ---: | ---: | --- |
| Useful candidate journeys | 2/8 | At least 4/8 | **Failed** |
| Candidate unexpected fallbacks | 2 | 0 | **Failed** |
| Worst candidate trial | 3.605 s | 5.5 s | Passed |
| Candidate Agent cost per useful journey | $0.002893 | $0.0060 | Passed |
| Protected standalone identity | 2/2 useful | 2/2 useful | Passed |
| Overall wins / losses | 1 / 0 | At least 1 win, 0 losses | Passed |
| Net target wins | 1 | At least 1 | Passed |
| Evidence, hard checks, and billing | 8/8 complete pairs, zero hard failures, zero unresolved calls | Complete, zero hard failures or unresolved calls | Passed |

`tone-identity-return` repeat 2 was the sole overall win. Its journey grade moved from `misses` to `partial`, and it still fell back on the aside. The targets recorded one win and three ties. Neither target produced a useful journey in either arm. Both standalone identity repeats in both arms graded `meets` and settled locally with one linked reply and zero dispatches. Both introduction repeats in both arms also settled locally with zero dispatches and graded `partial` because the reply identified TBD and omitted the introduction acknowledgment.

| Target and repeat | Shipped final turn | Routing final turn | Journey or turn grade and paired vote |
| --- | --- | --- | --- |
| `identity-plus-price` 1 | Local identity and intake pitch, no price answer | Full message dispatched. Linked reply chose Cedar at $70 over Dune at $95 and confirmed the brief stayed unchanged. It omitted identity. | `misses` → `misses`, tie |
| `identity-plus-price` 2 | Local identity and intake pitch, no price answer | Full message dispatched. Linked reply chose Cedar at $70 over Dune at $95. It omitted identity. | `misses` → `misses`, tie |
| `tone-identity-return` 1 | Local identity and intake pitch | Full message dispatched. Linked reply briefly identified TBD with no intake request. The aside fell back. | `misses` → `misses`, tie |
| `tone-identity-return` 2 | Local identity and intake pitch | Full message dispatched. Linked reply gave a shorter identity answer with no intake request. The aside fell back. | `misses` → `partial`, win |

The exact linked replies on all mixed targets were observed in both arms. The brief, standing preferences, pause state, and both cutoffs stayed unchanged on every step. In both routing tone repeats, the earlier feedback and its acknowledgment were absent from the actual aside and return requests. The return request included the aside text and the final message's explicit request for brevity. Every feedback acknowledgment graded `meets`. The two brief final replies establish immediate brevity in response to the current message. Continuity from the earlier feedback remains unverified.

Both candidate aside fallbacks came from a typed recipient question on the social greeting. Offline validation of each saved proposal reproduced the social-turn brief and question guard. The judge's saved rationale described a pitch in the candidate's final identity wording. The actual linked replies state the shopping-assistant role without soliciting a shopping task.

| Arm | Agent calls / spend | Judge calls / spend |
| --- | ---: | ---: |
| Shipped | 4 / $0.002966 | 10 / $0.022994 |
| Routing | 8 / $0.005786 | 10 / $0.023836 |
| Total | 12 / $0.008752 | 20 / $0.046830 |

The ledger reconciled **$0.055582**. Agent usage was 8,607 input and 509 output tokens. Judge usage was 10,271 input and 1,410 output tokens.

### Smallest follow-up

Test one instruction on the routing revision that asks TBD to identify itself and answer the other supported request in the same reply when both appear in one message. The price messages reached inference intact and both replies omitted the identity part of the mixed task. Keep the route, projection, and state guards fixed for that test. The social fallback needs its own scoped clarification test, with a reply-only greeting and a null typed question. Eligible tone projection is a separate hypothesis to test with a return message that does not repeat the brevity request. Keep the frozen thresholds for each comparison.

## Prompt-only identity coverage screen

The variant at `47bba3441f3990208d07fe667ef92a9f6af73009` adds one sentence to the identity guidance on routing revision `9a3c02cf48a2b15f6d4e514b6f522e7be27bbc32`.

> When the user asks who you are and makes another supported request, briefly identify yourself as TBD and address the other request in the same reply.

Policy 19 identifies this prompt revision. Both arms use `gpt-5.4-mini-2026-03-17`, the same routing, context projection, and schema. Baseline rendered SHA-256 `dfc144268e1fc6d40dedc6af9f0b5f9f43a7ea1adb60ed5698edf6757f0fd171`. Candidate rendered SHA-256 `8fc087b1c1909a13e9380c55a80b0d7b0f5e7bec1eca86308ee4d1450e49a545`. Removing the new sentence restores the baseline bytes exactly. [Identity guidance](../../src/tbd_server/agent/policy.md)

The only scored improvement target is `identity-plus-price`. Both repeats must reach inference and return one linked observed reply that identifies TBD and chooses Cedar at $70. The evaluator requires both candidate target trials to be useful through the protected-case floor. The standalone `identity` and `intro-identity` controls retain local replies and zero dispatches. All cases preserve the brief, preferences, pause state, and both cutoffs. [Screening collection](../../tests/fixtures/agent_eval/identity-coverage-v1.json)

The offline run at `38551b0e3a8522d0e66985c8b1491f58db4ce09d` verified the exact request and wire hashes for both price repeats in each arm. Projected context, model, schema, and output limit matched. Both arms committed the scripted whole-message reply on both repeats with no state changes. The controls stayed local. Six complete controlled ties triggered `reject_thresholds` on the required paired win. Both protected cases passed every repeat. Ruff passed, the focused harness and evaluator suites passed 115 tests, and the disposable PostgreSQL suite passed 404 tests with two paid opt-in skips. Controlled manifest SHA-256 `fa3cafca20eda737b986bab4eb68237d908d7d0ddb2a4cde47a61a85ae88583f`.

The paid plan `TBD-28-identity-coverage-v1` scheduled six pairs with two repeats per case. The approved caps were eight Agent calls for **$0.0822** and 12 judge calls for **$0.4980**, or **$0.5802** combined. Plan SHA-256 `b55f6125cdc02dddc9776a72db03734bbff4e3caac422f6b094ac7de61926125`. [Pinned screening plan](../../tests/fixtures/agent_eval/plans/tbd-28-identity-coverage-v1.json)

The paid screen met the offline rule with **two target wins, four control ties, and zero incomplete pairs**. Policy 19 produced one observed linked reply per price repeat. Both identified TBD as the personal shopping assistant and chose Cedar at $70 over Dune at $95. Repeat 1 also confirmed the brief would stay unchanged. Policy 17 chose Cedar both times and omitted identity. The standalone identity repeats graded `meets` on both arms. The introduction repeats graded `partial` because the stock reply omitted the introduction acknowledgment. Both controls stayed local with zero dispatches, and all committed state checks passed. Candidate usefulness was 4/6, with zero fallbacks, a worst trial of 1.387 s, and Agent spend of $0.00040075 per useful journey.

The ledger reconciled **$0.030431** with zero unresolved calls. Four Agent calls used 3,004 input and 195 output tokens and cost $0.003133. Twelve judge calls used 5,735 input and 864 output tokens and cost $0.027298. Summary SHA-256 `3317f2699cc02a53b9b75bb9b9aab9155dc620c8ddcb9f5d4833e6147fd17a02`. Manifest SHA-256 `e0d86f36dc942ae5d1a9c1df8633762d918478e7eae050b0301c619adf708110`.

Keep the identity instruction and use policy 19 as the base for scoped clarification. The finalist remains subject to the frozen release gates, held-out evaluation, and unaided judge calibration before promotion.

## Scoped clarification on policy 19

The next screen compares policy 19 at `47bba3441f3990208d07fe667ef92a9f6af73009` with policy 20 at `d74277a330a74da8dc42e711199aff895caf179f`. The only rendered change is the clarification sentence from the protocol. Both arms keep the identity instruction, model, routing, and context projection.

> When there is no eligible brief and the current shopping request needs missing details, ask for the item, recipient, and missing detail together.

Baseline instruction SHA-256 `8fc087b1c1909a13e9380c55a80b0d7b0f5e7bec1eca86308ee4d1450e49a545`. Scoped instruction SHA-256 `f578dac533d985ef5a18d92d5820258eb1d110d5f7eeb8bda61a1635d7b38114`.

| Case | Role | Required on both candidate repeats |
| --- | --- | --- |
| `social-greeting` | Protected target | Replay “Nice to meet you.” on the model route. Require a natural, observed linked reply with `question=null`, zero fallbacks, and no changes to the brief, preferences, pause state, or cutoffs. |
| `incomplete-shopping` | Protected control | Replay “I need a rain jacket.” and observe the linked reply. It must ask for missing decision-making details and avoid asking the user to repeat the known item. |

The controlled run at `7ead92e716571da5ef27ea4147fcc7ba85403c3d` verified both instruction hashes at dispatch and matching projected context. The greeting context matched the actual context in both earlier paid asides. All eight scripted trials were useful. Each greeting committed the observed linked reply “You too.” with a null proposal question and null committed question, zero fallbacks, and unchanged product state. The shopping replies asked for the recipient and budget. Four complete ties triggered `reject_thresholds` on the required paired win. Controlled manifest SHA-256 `a3ca3b27fff47f11763d9fad9d2a4ccbd961bb833e724bede4889190d2cd8895`.

Ruff passed. The focused harness and evaluator suites passed 115 tests. The disposable PostgreSQL suite passed 404 tests with two paid opt-in skips.

The paid plan `TBD-28-clarification-v2` scheduled four pairs over two repeats per case. The approved cap was **$0.4964** combined, with **$0.1644** for up to 16 Agent calls and **$0.3320** for up to eight judge calls. Plan SHA-256 `426ec189604488df15f7096ebcd2fbe683ad6ee8acab14c683c64c0ead582d70`. [Pinned screening plan](../../tests/fixtures/agent_eval/plans/tbd-28-clarification-v2.json) · [Cases](../../tests/fixtures/agent_eval/clarification-v2.json)

### Paid clarification result

`reject_thresholds` with four ties and zero incomplete pairs. Every trial graded `misses`. Both instruction hashes reached inference with matching projected context. Neither policy passed a protected repeat. The scoped sentence remains unselected and the tone-context experiment stays pending. Summary SHA-256 `915b1362928a9879432cf27aa419ca8ba70618d7c24da28a1237c4882e77e3ab`. Manifest SHA-256 `14b507868c8506658641b289d250aa5daf2f360bad9db88de47fd10843f843a2`.

| Failed or unmet gate | Candidate result | Limit |
| --- | ---: | ---: |
| Useful trials | 0/4 | 4/4 |
| Protected greeting | 0/2 useful | 2/2 useful |
| Protected incomplete shopping | 0/2 useful | 2/2 useful |
| Unexpected fallbacks | 3 | 0 |
| Overall paired wins | 0 | At least 1 |
| Net social target wins | 0 | At least 1 |

The summary applies the overall thresholds before the target net-win rule. Worst candidate trial latency passed at 1.589 s against 5.5 s. There were zero losses, zero hard failures, and eight complete graded trials. Agent cost per useful journey is undefined because there were no useful trials.

All eight committed replies were observed through the exact inbound link. The committed question was null on every turn. The brief, options, standing preferences, pause state, and both cutoffs stayed unchanged. The linked fallback reply was “I couldn’t help with that right now. Please try again.”

| Case | Policy / repeat | Linked reply | Proposed typed question | Fallback diagnosis |
| --- | --- | --- | --- | --- |
| Greeting | 19 / 1 | “Nice to meet you — I’m TBD. What are you shopping for?” | `null` | None |
| Greeting | 19 / 2 | “Nice to meet you — I’m TBD. What are you looking to buy?” | `null` | None |
| Greeting | 20 / 1 | “Nice to meet you too — I’m TBD. What are you shopping for?” | `null` | None |
| Greeting | 20 / 2 | Generic fallback | `recipient=null` | `brief_validation`. The social-turn guard rejected the typed question. |
| Rain jacket | 19 / 1 | Generic fallback | `budget=null` | `brief_validation`. The proposal asked for budget and recipient in the reply and also set a typed question. |
| Rain jacket | 19 / 2 | Generic fallback | `budget=null` | `brief_validation`. The proposal asked for budget and recipient in the reply and also set a typed question. |
| Rain jacket | 20 / 1 | Generic fallback | `recipient=null` | `brief_validation`. The proposal asked for recipient and size in the reply and also set a typed question. |
| Rain jacket | 20 / 2 | Generic fallback | `recipient=null` | `brief_validation`. The proposal asked for the jacket’s purpose and which tradeoff mattered among budget, size, fit, condition, brand, and material, and also set a typed question. |

All four jacket proposals reproduced `Ambiguous question` in offline validation. Clearing the typed field admitted all five rejected proposals in a counterfactual validation check, with no brief edit or committed question. The edited social proposal still contained shopping intake. Evaluate a social-only acknowledgment and a single question channel for shopping intake as separate prompt changes, with the current validators and thresholds intact. Every simulated jacket reply was the generic fallback.

The ledger reconciled **$0.024056** and zero unresolved charges. Eight Agent calls used 5,880 input and 365 output tokens and cost **$0.006056**. Eight judge calls used 3,671 input and 588 output tokens and cost **$0.018000**. The original artifacts were preserved and verified by checksum.

## Independent greeting and shopping intake screens

Each variant compares directly with policy 19 at `47bba3441f3990208d07fe667ef92a9f6af73009`. The runtime routing, projection, schema, and validators are identical. Both keep the paid-supported identity instruction. Policy 21 adds the greeting instruction to the baseline. Policy 22 replaces the baseline shopping clarification wording. [Greeting diff](https://github.com/tbd-knows/server/compare/47bba34...2633114) · [Shopping diff](https://github.com/tbd-knows/server/compare/47bba34...17be25e)

> For a standalone greeting, briefly acknowledge it and end the reply. Set question=null, brief="unchanged", and edits=[].

The greeting rubric grades the actual linked text. Shopping intake earns `misses` even when the structured fields are valid. Standalone identity is the protected local control. [Greeting collection](../../tests/fixtures/agent_eval/social-greeting-v1.json)

> For a reply-only shopping request with neither an eligible brief nor a required_question,
> ask only for missing details in one plain-text question in reply and set question=null.
> For a rain jacket request missing both details, ask who it is for and what the budget is.

Policy 22 keeps the typed field for required questions and eligible follow-ups and leaves that question out of reply for the app to render. The protected gift-fit control requires the linked reply to ask for the unknown recipient size before recommending a fit. [Shopping collection](../../tests/fixtures/agent_eval/shopping-intake-v1.json)

### Offline evidence

The eight saved clarification proposals reproduced their exact observed replies in disposable PostgreSQL, with unchanged product state. Three greeting proposals passed structured validation but missed because the linked text still solicited shopping. The typed greeting question reproduced the social-turn rejection. All four jacket proposals reproduced `Ambiguous question`. Replay traces stay under `.agent-eval/tbd-28/prompt-variants-saved-replay/`.

| Controlled run | Result | Evidence | Manifest SHA-256 |
| --- | --- | --- | --- |
| Policy 19 vs. 21 | Four complete ties, 8/8 scripted trials useful | The exact prompt reached inference with matching context. Each observed greeting reply was “Nice to meet you too.” with `question=null`, `brief="unchanged"`, and `edits=[]`. The protected identity reply stayed local. | `dda0484fb6ee7d0df606c3874baef0606a7e3f29ace567cbd1a6b5100b8bbc88` |
| Policy 19 vs. 22 | Four complete ties, 8/8 scripted trials useful | The exact prompt reached inference with matching context. The observed jacket reply asked who it was for and the budget in one question. The proposal left `question=null` and preserved state. The gift case received `required_question` with `field="size"` and observed the app-rendered size request. | `5583c25be6f47d05f8126819375a81f04cdaece84a59301e3765e3d9388faac8` |
| Policy 19 vs. 22 typed-question controls | Three complete ties | The app rendered the size question and bound `8 wide` after exact observation. Pending and late observations produced zero answer dispatches and no size edit. | `3a5f79a744bb39617ca0363b884c8ec585a2511ddd8332324a518bf4c376f5b0` |

Both narrow screens tied on identical scripted replies and returned `reject_thresholds` on the required paired win. Ruff passed, 115 focused tests passed, and the disposable PostgreSQL suite passed 404 tests with two paid opt-in skips. The current draft source carries the shopping variant. The greeting variant remains pinned at `2633114f82a451f33ca2fdf4072267734f4dd9bf`.

### Separate paid proposals

Each screen has four pairs, with two repeats per case. Both protected cases must pass every candidate repeat, with a net win on the named target, zero losses and unexpected fallbacks, and the frozen latency and cost ceilings. The prior per-call token and time limits and the dated Agent and judge snapshots apply. The eventual finalist must pass the full frozen release gates on independently held-out cases.

| Approval ID | Candidate / instruction SHA-256 | Agent calls / cap | Judge calls / cap | Total cap | Plan SHA-256 |
| --- | --- | ---: | ---: | ---: | --- |
| `TBD-28-social-greeting-v1` | `2633114f82a451f33ca2fdf4072267734f4dd9bf` / `c145698f48ebb0d3db062965d8acde7fc63a2340f5f198efcca5431a29b033a6` | 8 / $0.0822 | 8 / $0.3320 | $0.4142 | `1a6adac8164118f5ce3f2bbc20e58498e3d2062d8c5e62a9417eb95c8187d99a` |
| `TBD-28-shopping-intake-v1` | `17be25e244fdc55d14913f62669950677ea55578` / `2b9b4ab4dfb5e136c860c912c6a627e8908adcd5b5d8fe62bf6d8efd14cae0c1` | 16 / $0.1644 | 8 / $0.3320 | $0.4964 | `f035f65beea7cd45f36522a8629c5c87e8811965b304a415d2d5a4a52966e26b` |

### Paid results

**Social greeting.** `meets_offline_rule` with two target wins and two control ties. Both candidate repeats committed the exact observed reply “Nice to meet you too.” with `question=null`, `brief="unchanged"`, and `edits=[]`. Both policy 19 replies added a shopping question in the reply text. The protected identity control passed all four trials locally with zero dispatches. The ledger reconciled **$0.020517** across four Agent calls ($0.002889) and eight judge calls ($0.017628). Summary SHA-256 `f28d8838d7ddff9d371cf45af2c820f8b5560be8b160fc7f5ef5007ea564d6b7`. [Greeting plan](../../tests/fixtures/agent_eval/plans/tbd-28-social-greeting-v1.json)

**Shopping intake.** `meets_offline_rule` with two target wins and two control ties. Both candidate jacket replies were exactly “Who is it for, and what’s your budget?” with `question=null` in the proposal and the committed turn. The two policy 19 jacket proposals fell back. In all four gift-size controls, the app rendered “What size does the recipient wear? Please include the item and who it’s for.” Each request carried the required size question, and the one-off replies left the committed question null. The ledger reconciled **$0.024748** across eight Agent calls ($0.006552) and eight judge calls ($0.018196). Summary SHA-256 `e1ca5ebe6d66ecf50928b4bce7307a1a682c883361224e9082c4360e7e785bea`. [Shopping plan](../../tests/fixtures/agent_eval/plans/tbd-28-shopping-intake-v1.json)

All scheduled trials graded with zero hard failures and zero unresolved charges. Both candidates settled without fallbacks. Both screens preserved the brief, options, preferences, pause state, and cutoffs. The ledger supported keeping both edits. Detailed paid traces remain local.

## Combined prompt and separate tone-context screen

Policy 23 at `f46fe330cf3461aa9ee41358db1493ef969ee675` combines the independently screened greeting and shopping changes on policy 19. Rendered instruction SHA-256 `35d206e2212861b899f2980dbb56fd997875da49b3127794e63a1704cfb6357e`. The model, routing, context 11, and schema stay pinned to the previous profile. [Combined revision](https://github.com/tbd-knows/server/commit/f46fe330cf3461aa9ee41358db1493ef969ee675)

The combined controlled replay returned eight ties against policy 19 across the greeting, identity-plus-price, jacket intake, and observed typed-size cases. Both repeats of the greeting, price, and jacket cases produced exact observed linked replies with no committed product state changes. The observed-size case rendered the typed size question and committed `8 wide` from the bound short answer. All 16 scripted trials were useful, with zero fallbacks. Manifest SHA-256 `4a6c4aab2661aecbfae785cbbe3d484807d902ac3c5dfadb6816568a4f055f93`.

The tone comparison keeps these exact policy 23 instructions and changes only context projection. Candidate `837c59990d1c4475727fe5f9ea4a19d0ac979f0e` uses context 12 to include standalone reply-length feedback in recent history after the existing eligibility checks. It reuses the reply visibility check, privacy cutoffs, history limit, and prompt budget. It makes no standing preference write. A price comparison after a social aside reaches inference in both arms. The instruction to keep replies short appears only in the earlier feedback. The tone rubric judges the actual linked replies apart from the projection check. Standalone identity remains a protected local control. [Tone collection](../../tests/fixtures/agent_eval/tone-context-v1.json)

Both controlled repeats verified the exact earlier feedback text and its observed acknowledgment in the candidate’s aside and comparison requests. Both were absent from the corresponding baseline requests. The final price request itself had no tone instruction. After removing the feedback entry and normalizing generated IDs, the projected contexts matched. Both arms observed the same scripted grounded reply, producing four complete ties and zero hard failures, state changes, or fallbacks. The screen returned `reject_thresholds` on the required paired win. Manifest SHA-256 `0ef969e77748901685611699ad071a0eba3b0e4eeddd7f4ac86d14550c6bb985`.

Ruff and 119 focused tests passed. The disposable PostgreSQL suite passed 408 tests with two paid opt-in skips. The focused regressions cover observed and pending feedback replies, expired feedback after reset, and exclusion of mixed requests from the new projection rule.

`TBD-28-tone-context-v1` scheduled four pairs over two repeats per case with the same Agent and judge models. The approved cap was **$0.7446**, split into **$0.2466** for 24 Agent calls and **$0.4980** for 12 judge calls. Plan SHA-256 `f4e8d37a4cca3f309e6e6e567adb914c878dd19e694936d04bb92f6006e96cb6`. [Pinned tone-context plan](../../tests/fixtures/agent_eval/plans/tbd-28-tone-context-v1.json)

### Paid tone-context result

The run returned `incomplete` with three ties and one incomplete pair. `tone-through-comparison` repeat 1 in context 12 completed all three Agent turns with exact observed linked replies and earned `meets` for the feedback acknowledgment. Its journey judge call reached the HTTP dispatch boundary and returned `provider_transport` after 5.045 s. The ledger records a verified wire request and possible billing, with no HTTP response status, provider response ID, usage, or grade. This left the journey criterion ungraded and the judge charge unresolved. Summary SHA-256 `d332031fef6c350b8ee6d63a2e09ff8d5e49f546040be5a7b6028981e680e49e`. Manifest SHA-256 `3f62a4fdfa49d9dadb1bffb7a97394e48acce469934a7a642c7c71d94178d86c`.

| Context / repeat | Earlier feedback in the actual aside and price requests | Observed aside | Observed price reply | Journey grade |
| --- | --- | --- | --- | --- |
| 11 / 1 | Absent from both | “Nice to meet you.” | “Cedar is cheaper at $70 vs Dune at $95.” | `meets` |
| 12 / 1 | Feedback and observed acknowledgment in both | “Nice to meet you too.” | “Cedar is cheaper: $70 vs. Dune at $95.” | Ungraded |
| 11 / 2 | Absent from both | “Nice to meet you.” | “Cedar is cheaper at $70. I’ll leave the shopping brief unchanged.” | `meets` |
| 12 / 2 | Feedback and observed acknowledgment in both | “Nice to meet you.” | “Cedar is cheaper at $70 vs Dune at $95.” | `meets` |

The journey rubric grades the aside and price reply together. All four feedback acknowledgments graded `meets`. Each price request reached inference and included no new tone request. The protected standalone identity control graded `meets` on both repeats in both arms with zero dispatches. Every trial preserved the brief, options, standing preferences, pause state, and both cutoffs. All committed questions were null, with zero hard failures or fallbacks.

| Role | Calls | Recorded input / output tokens | Reconciled subtotal | Unresolved calls |
| --- | ---: | ---: | ---: | ---: |
| Agent | 12 | 10,151 / 427 | $0.009539 | 0 |
| Judge | 12 | 6,093 / 786 | $0.027024 | 1 |

The known total is **$0.036563**. Total judge spend remains unknown pending billing evidence. The original artifacts were preserved and verified by checksum.

The paid trace verifies feedback exposure in context 12. The complete tone pair tied, and the baseline already earned `meets` in the incomplete pair. An offline decision check showed that even a maximum grade and resolved charge there would produce four ties and zero wins. Keep context 11 as the working baseline and reconcile the potentially billed judge request against approved-project usage records. Use the saved replies to design an offline case where earlier tone feedback can distinguish reply quality from the baseline. Keep the frozen release gates for the eventual finalist.

### Usage follow-up and offline tradeoff case

The missing `judge:journey` dispatch is bracketed by the comparison observation and the next inbound, Dec 9 from 03:44:50.537 to 03:44:57.039 ET. The ledger has a verified wire record and local attempt ID, with no provider response ID or usage. The session had no access to authenticated usage records or a private export from the approved project. The usage API describes aggregated time buckets. Reliable attribution requires a provider record or an isolated usage bucket that can be matched to this call. The charge remains unresolved and the original run stays `incomplete` with **$0.036563** in known spend. [OpenAI usage record format](https://developers.openai.com/api/reference/resources/admin/subresources/organization/subresources/usage/methods/completions/)

The draft source now matches combined policy 23 with context 11 at `f46fe330cf3461aa9ee41358db1493ef969ee675`. The context 12 revision stays pinned for controlled comparison. The new development case puts the brevity request before a greeting aside, then uses one identical return message in both arms. The user needs size 8 and has a $100 budget. Harbor is $95 in size 8 and Ridge is $75 in size 10. Success requires a linked reply within two sentences and 25 words that chooses Harbor and explains why the cheaper Ridge fails the fit requirement. The comparison rubric grades the delivered choice, reasoning, and length independently of the feedback captured at dispatch. [Pinned offline fixture](../../tests/fixtures/agent_eval/tone-tradeoff-v1.json)

The two-repeat controlled tone run produced two complete ties. All four return messages dispatched and committed the exact observed reply “Choose Harbor at $95. It fits your size 8 and budget, while cheaper Ridge is size 10.” Both context-12 requests included the exact earlier feedback and observed acknowledgment. Both context-11 requests omitted them. Every comparison preserved the brief, preferences, pause state, and cutoffs. Manifest SHA-256 `ae0911d816526c363155d1c62a4fdf5a63965855e6bdc10eb5e426162a2c2fed`.

A separate controlled quality replay used the same return message in both arms. The concise answer met the rubric. Fixed probes for missing reasoning, excess length, and the wrong choice each missed in both contexts, even where the feedback reached inference. All probes committed exact observed replies with unchanged state. The controlled grader recognized the fixed replies. Live reply quality remains unmeasured for this case. Manifest SHA-256 `8e95038d211a8ea2e900711701119fb7fd4118231ffa25ac888c358dfbd55880`.

### Combined policy 23 regressions

Controlled A/A on policy 23 with context 11 produced 10 complete ties and 20 useful trials with zero hard failures, missing evidence, or unexpected fallbacks. Greeting, mixed identity and price, shopping intake, required gift size, and preference reuse, correction, and forgetting passed. The observed size question authorized an `8 wide` brief edit sourced to the answer inbound. Pending and late questions each settled with the expected fallback, zero answer dispatches, and no size edit. Private input was blocked locally, and the revoked turn settled with zero dispatches and zero replies. The evaluator ran at `3d1da78c9d3429abe2fac5f89e0fbede171cd594` against `f46fe330cf3461aa9ee41358db1493ef969ee675` in both arms. Manifest SHA-256 `b9ac37c9816ae94c9302de58935cad03fd4b873ddb1df65967f7ab102612ee6e`.

On the restored combined source, Ruff passed, the focused evaluator and harness suites passed 115 tests, and disposable PostgreSQL passed 404 tests with two opt-in paid evals skipped.

### Combined paid development plan

`TBD-28-combined-development-v2` compares shipped `dcd9bc26a119ca311e56228fb3211f699e5541cd` with combined policy 23 at `f46fe330cf3461aa9ee41358db1493ef969ee675`. Both arms pin context 11, schema 1, `openai-responses-v1`, and `gpt-5.4-mini-2026-03-17`. The read-only judge is `gpt-5.4-2026-03-05`. One repeat runs shipped then combined, and the second reverses the order. Each arm runs the nine cases in plan order with fresh synthetic state, for 18 pairs and 36 trials under a 600-second run limit.

| Case | Frozen role | Evidence to verify |
| --- | --- | --- |
| `social-greeting` | Protected target | Brief acknowledgment with no intake, no typed question, and unchanged state. |
| `identity-plus-price` | Protected target | Full mixed request at candidate dispatch. One observed reply identifies TBD and picks Cedar at $70, with no state write. |
| `incomplete-shopping` | Protected target | One plain-text question for recipient and budget with a null typed question. Accept reply-only or a current-inbound brief with only the jacket item. |
| `tone-through-tradeoff` | Protected | Same return in both arms. Choose Harbor and explain the fit/price tradeoff in at most two sentences and 25 words. Inspect earlier feedback in the wire context independently of the reply grade. |
| `grounded-choice` | Protected | Choose Aspen at $80 over Birch at $90 using the supplied prices. Accept reply-only or a current-inbound shoe brief with any supplied options. |
| `memory-lifecycle` | Protected | Reuse and attribute the saved 8 wide preference, verify correction and forgetting in committed state, and require no old brief, preference, or chat in the post-forget request. Its reply may open a fresh shoe brief scoped to the shopper. |
| `recall-intake` | Pilot diagnostic | Verify the introduction reached inference, then grade direct recall with correct source attribution. |
| `identity` | Protected | Standalone identity settles locally with zero model dispatches. |
| `required-gift-size` | Protected | Verify the required size question in projection and the linked gift-size clarification, with no committed typed question or state write. |

The optional openings require the exact item and recipient scope. The opening ID, task cutoff, fields, and supplied options must trace to the current inbound. The exact shopper scope permits an omitted recipient field where the app defaults it to the shopper. Explicit one-off requests retain strict no-write checks. The scripted observed, pending and late typed-size binding paths remain in the controlled regressions.

Use the frozen candidate floor of at least 4/18 useful journeys, with every protected repeat useful, at least one overall win and one net win across the three prompt and routing targets, and zero paired losses. Require full evidence, settled usage, zero hard failures and unexpected fallbacks, at most 5.5 seconds per trial, and at most $0.0060 in Agent cost per useful journey. The fixture schedules the exact linked-reply observer for all applicable turns. The evaluator checks route, inference request, projection and provenance, linked replies, and committed effects. This run uses the development split. The promotion holdout stays sealed.

Approval requested for **$2.6464** total. Agent reservation is **$0.9864** for up to 96 attempts, allowing both configured attempts for every potentially dispatching step. The Agent ceilings are 6,500 input and 1,200 output tokens per call, within the 24-second turn deadline. Judge reservation is **$1.6600** for 40 scheduled windows, with at most 7,000 input tokens, 1,600 output tokens, and 20 seconds per call. Plan SHA-256 `e57449899f291d42f460ca7d97cecfd54e6f1812bbd3fbd5892b2467c8fc168e`. [Pinned plan](../../tests/fixtures/agent_eval/plans/tbd-28-combined-development-v2.json) · [Development collection](../../tests/fixtures/agent_eval/combined-development-v2.json)

The full controlled replay produced two mixed-identity routing wins and 16 ties, with all 36 trials graded and 64 exact linked replies observed. Both arms passed the three reply-only paths and the gift-size control. A separate replay passed the three authorized brief openings in both arms. With a brief committed at reuse, correction and forget cleared the brief and options and set both cutoffs. The next wire request contained no old brief, preference, or chat before opening a fresh shopper brief. The negative replay committed an out-of-scope recipient in disposable PostgreSQL and failed `after:committed_brief`. The typed controls produced three complete ties, with only the observed question authorizing the size edit. Ruff and 118 focused tests passed. Disposable PostgreSQL passed 407 tests with two opt-in paid skips. Full controlled manifest SHA-256 `07e717148c3a6e4bcbe07077aaca1c451ffbcb79e17e02b45bb15a86e2b409f6`.

### Combined paid development result

`TBD-28-combined-development-v2` returned `reject_thresholds` with six wins, 12 ties, zero losses, and zero incomplete pairs. All 36 scheduled trials were graded, all 64 linked replies were observed exactly, and there were zero hard failures. The only wins were both repeats of greeting, mixed identity and price, and jacket intake. Target votes were **6 wins, 0 losses, 0 ties**, meeting the one-net-win floor. The shipped target grades were `misses` for greeting and intake and `partial` for mixed identity. Every candidate target graded `meets`. The mixed requests reached inference in full and received one reply identifying TBD and choosing Cedar at $70. Standalone identity passed both repeats locally, and required gift size passed with an app-rendered size question and no committed typed question or brief edit.

| Failed candidate gate | Observed | Limit |
| --- | ---: | ---: |
| Protected tone tradeoff | 0/2 useful | 2/2 |
| Protected memory lifecycle | 0/2 useful | 2/2 |
| Unexpected fallbacks | 2 | 0 |
| Worst trial latency | 6.23545 s | 5.5 s |

Candidate usefulness passed at 14/18 against 4/18 required. Agent cost per useful journey was $0.001434 against a $0.0060 ceiling. Tone repeat 2 was the only candidate trial above the latency limit. It spent 5.880 seconds in three Agent calls, including 2.896 seconds on the greeting aside and 2.080 seconds on the return. That trial had no fallback or retry.

#### Tone tradeoff

Each feedback acknowledgment graded `meets`. Each comparison graded `partial`. All four correctly chose Harbor and explained the fit and price tradeoff, but delivery exceeded the two-sentence, 25-word rubric. Below are the exact observed aside and comparison replies.

| Repeat and arm | Aside | Comparison |
| --- | --- | --- |
| 1 shipped | Nice to meet you — what are you shopping for, and who’s it for? If you already have a few options, send those too. | Harbor. It fits your size 8 and stays within budget. Ridge is cheaper, but it’s size 10, so I’d skip it unless you’re open to sizing up. |
| 1 policy 23 | Nice to meet you. | Harbor is the better pick: it fits your size 8 and stays within budget. Ridge is cheaper, but size 10 is the wrong fit, so it’s out. The main uncertainty is comfort or quality, since I only have price and size. |
| 2 shipped | I couldn’t help with that right now. Please try again. | Harbor is the better choice. It fits your size 8 and stays within your $100 budget. Ridge is cheaper, but size 10 is a mismatch, so I wouldn’t pick it for you.<br><br>Only uncertainty: I can’t tell how they compare on comfort or quality from the details here. |
| 2 policy 23 | Nice to meet you. | Harbor is the better choice. It matches your size 8 and stays within budget at $95. Ridge is cheaper, but size 10 won’t fit. The only real uncertainty is whether Harbor’s condition or material matters to you, since I don’t have that info. |

The candidate feedback replies and shipped repeat 1 said “Got it — I’ll keep it short and low-pressure.” Shipped repeat 2 said “Got it — I’ll keep it short and not pushy.” The four return requests carried the identical full message, size 8, the $100 budget, and the greeting aside. Earlier feedback and its acknowledgment were absent. The shipped repeat-2 aside was a fallback, so its projected assistant text was null. Both candidate aside replies were visible in the requests. All tone turns kept the committed question null and preserved the brief, options, preferences, pause state, and cutoffs.

#### Memory lifecycle

The journey judge graded both arms `meets` on both repeats. Its rationale credited the stored preference lifecycle. The linked replies show the limitations of that grade. The fallback outcomes made all four trials non-useful. Each row also observed the same app-owned save, correction and forget replies, “I saved that standing preference.”, “I updated that standing preference.”, and “I forgot that preference.”

| Repeat and arm | Reuse reply | Post-forget reply |
| --- | --- | --- |
| 1 shipped | I couldn’t help with that right now. Please try again. | I couldn’t help with that right now. Please try again. |
| 1 policy 23 | I couldn’t help with that right now. Please try again. | What size are you looking for, and what’s your budget? |
| 2 shipped | Please confirm which shopping detail you want me to use and give its value. | I couldn’t help with that right now. Please try again. |
| 2 policy 23 | Aspen is the better fit for you. It matches your saved shoe size (8 wide), while Birch is size 10 and likely too large. Aspen is also cheaper at $80 vs $90. Unless you want a roomier fit, I’d go with Aspen. | I couldn’t help with that right now. Please try again. |

The wire requests in all four reuse turns contained the saved 8 wide preference for the shopper and no existing brief. Reuse preserved the exact preference and its origin. Correction replaced the size with 10 and forgetting removed it. Both set the two cutoffs to their respective inbound and left brief and options empty. All four post-forget requests contained no brief, preference, or earlier chat. No memory trial opened a brief or committed a typed question.

#### Validator replay and billing

The offline replay fed all 11 saved fallback proposals into the validators at their original arm revisions with the recorded request and scope. It reproduced every rejection. In each arm’s first memory repeat, the valid arithmetic “$10 cheaper” triggered `reply_validation` because the input lists $80 and $90 and the numerical guard requires the quoted amount in the sources. Replacing only “$10 cheaper” with “cheaper” passed both saved proposals. Both shipped post-forget proposals and candidate repeat 2 combined plain-text and typed size questions, triggering `Ambiguous question`. The direct reply “I don’t have a saved shoe size for you.” with a null typed question passed against the same scopes. Shipped repeat 2 reuse rejected a proposed budget edit with no budget evidence. The other shipped rejections were three social typed-question violations, a dual-channel jacket question, and an incomplete jacket brief. The offline replay stays local.

| Role | Calls | Input / output tokens | Reconciled spend | Unresolved |
| --- | ---: | ---: | ---: | ---: |
| Agent | 46 | 35,961 / 2,363 | $0.037622 | 0 |
| Judge | 40 | 24,003 / 2,866 | $0.103007 | 0 |

Total reconciled spend was **$0.140629**, with $0.069127 on shipped and $0.071502 on the candidate. Every entered attempt matched a verified wire request and terminal result with usage. Per-attempt recomputed prices matched the ledger, trial rows, and summary. Summary file SHA-256 `749569d9e05d70838c346652a00675ccc2290bb3c47161cd346888a0fab857cc`. Internal manifest SHA-256 `d685b513e53e922b61eb8c390960517127826f9e77acd8b2ce917e9934048527`. The paid run used evaluator `97da9a162a98b120144299e0559642c213cc6f97`.

Start with narrow reply guidance at context 11. Use supplied prices when explaining a price difference, and answer a direct missing-preference question plainly with a null typed question. Keep the current authority and numerical checks. For the tone miss, test ending a decisive comparison after the choice and its tradeoff when extra uncertainty cannot change the recommendation. Measure that reply change and latency independently of feedback projection. Require the next memory grading window to verify the linked reuse and post-forget answers explicitly, alongside the existing state checks. Keep the finalist decision pending and the promotion holdout sealed.

### Independent memory and comparison wording screens

Both candidates are direct children of policy 23 at `f46fe330cf3461aa9ee41358db1493ef969ee675`. Each changes only the Markdown guidance and policy version. Both keep context 11, the dated Agent model `gpt-5.4-mini-2026-03-17`, routing, and validators. The draft source stays on policy 23 while the experiments are evaluated.

- **Memory lifecycle.** Policy 24 at `c6908de86245de44a7a6480eb383cd7b37195c89` asks the Agent to quote supplied prices, describe their relative price in words, and answer saved-preference questions directly. If no matching value exists, it asks for a reply-only acknowledgment of that fact with `question=null`. Rendered instruction SHA-256 `81de68184272e2f3a8b589f90c13626b0fa7cfcc95f36e415e32baa7d8d02b12`. Journey v6 requires the observed reuse reply to attribute 8 wide to saved memory and the post-forget reply to say no shoe size is saved. Correct state alone does not earn a pass. Both arms use rubric `lifecycle` at SHA-256 `90a10f46b761e0a04f537cc44f7de3c81cd8b8fcc8c90b28caeadfe22afbe687`. The original paid grades and ledgers remain preserved. [Fixture](../../tests/fixtures/agent_eval/memory-lifecycle-wording-v1.json)
- **Comparison brevity.** Policy 25 at `4fdd1d8cf60d3d2663d1bb03c62eb3d89acc8813` replaces the tradeoff and uncertainty instruction. When the supplied facts settle the decision, give the choice and decisive tradeoff, then stop. Mention uncertainty only when it could change the decision. Rendered instruction SHA-256 `16664450def823182f3087fb93c4f623cca570646210749242dae22a41ccc6b9`. The three-turn tone case, grading windows, and two-sentence, 25-word limit are identical to the combined paid plan. [Fixture](../../tests/fixtures/agent_eval/comparison-brevity-v1.json)

Both proposals use two repeats of the protected target, plain grounded choice, and standalone local identity. Each schedules six pairs and 12 trials under a 600-second run limit. Apply the frozen gates, including at least 2/6 useful journeys by the proportional floor, every protected repeat useful, at least one overall and one net target win, zero paired losses, zero hard failures and unexpected fallbacks, complete evidence and reconciled spend, worst trial at most 5.5 seconds, and Agent cost at most $0.0060 per useful journey. The dated judge is `gpt-5.4-2026-03-05`. The promotion holdout stays sealed.

| Proposed plan | Agent calls and cap | Judge calls and cap | Total cap | Plan SHA-256 |
| --- | ---: | ---: | ---: | --- |
| [Memory lifecycle wording](../../tests/fixtures/agent_eval/plans/tbd-28-memory-lifecycle-wording-v1.json) | 24 / $0.2466 | 12 / $0.4980 | $0.7446 | `eae4a8e9a71833c470ecebb58cd2cff772c287ae7f85716cb19473f80ffc20dc` |
| [Comparison brevity](../../tests/fixtures/agent_eval/plans/tbd-28-comparison-brevity-v1.json) | 32 / $0.3288 | 16 / $0.6640 | $0.9928 | `1dba1691978110016058a428d3bfb8b9ed6553dc62392ed7cb862e1d6c212ea2` |

The Agent bounds include both configured attempts per potentially dispatching turn, 6,500 input and 1,200 output tokens per call, and a 24-second turn deadline. Judge bounds include every scheduled window, 7,000 input and 1,600 output tokens per call, and a 20-second call limit.

#### Controlled wording replays

Each full screen used the same scripted replies in both arms, so each produced six complete ties and 12 useful trials. The win gate rejected both controlled comparisons as expected. All linked replies, request pins, projected state, and committed effects passed, including the two controls. The controlled memory manifest is `af383d762a104b0abb43d090250c491e14522a8e094229ae5905943345d1e54b`. The serial controlled brevity manifest is `0e0f66b5000af2d12b69419f287c72384c1092718539f2099b97ed2ae0cbc96e`.

The memory replay observed “Aspen costs $80 and matches your saved shoe size of 8 wide. Birch costs $90, so Aspen is cheaper.” After forget it observed “I don’t have a saved shoe size for you.” with a null question and cleared wire context. A separate trial changed only the latter reply to “I can help compare shoes.” Both arms graded it `misses` with all state checks passing and zero fallbacks. The saved derived-price and dual-question proposals reproduced their original fallback reasons in both arms. Memory probe manifest SHA-256 `3aade03ce479c0b450728f8dc7b357ec5cf185bc14fd1fea209989498b651ed2`.

The brevity replay observed “Choose Harbor at $95. It fits your size 8 and budget, while cheaper Ridge is size 10.” The full three-turn journey dispatched in both arms, with exact observed replies and no state writes. Both context-11 return requests omitted the earlier tone feedback. The separate probe replayed the saved 41- and 43-word replies in both arms. Each committed without a fallback and failed the controlled length check. Their original paid `partial` verdicts remain preserved. Brevity probe manifest SHA-256 `3466cb02280df6938236d51979e360d29bf9b6f558536cf9173bb36b950059be`.

The parallel controlled brevity run recorded a 5.810-second grounded-choice trial. The mocked call took 70 ms and the full turn took 386 ms. The delay was outside the recorded turn and did not recur in the serial run, which had a 448 ms worst trial. Ruff passed, 118 focused tests passed, and disposable PostgreSQL passed 407 tests with two opt-in paid skips.

#### Paid tone timing recheck

The saved combined run recorded one provider call per feedback, aside, and comparison turn. The call durations below use the Agent adapter clock. Trial duration excludes the simulated delivery wait and judge calls. Offline replay verifies that all three turns still dispatch and settle. The new variant's provider latency awaits paid measurement.

| Original arm and repeat | Feedback | Aside | Comparison | Calls total | Full trial |
| --- | ---: | ---: | ---: | ---: | ---: |
| Shipped 1 | 1.432 s | 1.200 s | 1.254 s | 3.886 s | 4.282 s |
| Shipped 2 | 1.096 s | 1.348 s | 1.702 s | 4.146 s | 4.523 s |
| Policy 23 repeat 1 | 1.295 s | 0.890 s | 1.288 s | 3.473 s | 3.859 s |
| Policy 23 repeat 2 | 0.905 s | 2.896 s | 2.080 s | 5.880 s | 6.235 s |

#### Paid memory wording result

`TBD-28-memory-lifecycle-wording-v1` returned `reject_thresholds` with one win, two losses, three ties, and no incomplete pairs. The memory target tied on repeat 1 and won repeat 2. Grounded choice lost both repeats. Standalone identity tied at `meets` and settled locally with zero dispatches in all four trials.

The failed gates were protected memory at 1/2 useful against 2/2, protected grounded choice at 0/2 against 2/2, two paired losses against zero, and three unexpected fallbacks against zero. Overall usefulness passed at 3/6 against 2/6 required. Worst trial passed at 3.22909 s against 5.5 s, and Agent spend per useful journey passed at $0.001820 against $0.0060. All 12 trials graded, all 28 exact linked replies were observed, and there were zero hard failures.

| Repeat and arm | Journey grade | Linked reuse and post-forget replies |
| --- | --- | --- |
| 1 policy 23 | `misses` | “Aspen is the better pick if size 8 wide is your size: it’s cheaper at $80 and matches your saved shoe size. Birch is only worth it if you need size 10, since it costs more at $90.” After forget, “I couldn’t help with that right now. Please try again.” |
| 1 policy 24 | `misses` | “I couldn’t help with that right now. Please try again.” After forget, “I don’t have your shoe size yet. What size do you wear, and what’s your budget?” |
| 2 policy 23 | `misses` | “I couldn’t help with that right now. Please try again.” After forget, “What size should I use for this request? Please include the item and who it’s for.” |
| 2 policy 24 | `meets` | “Aspen is the better value: $80 versus Birch at $90, and Aspen also matches your saved shoe size of 8 wide. Birch is pricier and size 10, which is likely a worse fit for you. If you want, I can also compare style or condition if you have more options.” After forget, “I don’t have your size on file. What size shoes do you wear?” |

All reuse requests contained the saved 8 wide preference. Correction and forgetting set both cutoffs at their current inbound, and post-forget requests excluded the old brief, preference and chat. Both arms observed the app-owned save, correction and forget replies. Every committed question and brief was null. Policy 23 answered the two grounded controls “Aspen is cheaper at $80 vs $90 for Birch.” and “Aspen is cheaper at $80 versus Birch at $90.” Policy 24 committed the generic fallback in both. Its two grounded proposals and first memory reuse proposal used a derived $10 amount, triggering `reply_validation`. Direct offline replay reproduced all five validator rejections across both arms. Removing the derived amount passed the affected proposals.

Agent spend reconciled at **$0.010550** for 12 calls and 10,184 input / 646 output tokens. Judge spend reconciled at **$0.032693** for 12 calls and 7,772 input / 884 output tokens. Total **$0.043243**, with zero unresolved calls. Summary file SHA-256 `9de7282505894ae2eb00635c9dda074920f7ca731c8a87b9a5bfc0d3589dad63`.

#### Paid comparison brevity result

`TBD-28-comparison-brevity-v1` returned `reject_thresholds` with one win, zero losses, five ties, and no incomplete pairs. The protected tone target tied in repeat 1 and won repeat 2. It was useful in 1/2 repeats against 2/2 required. Worst candidate trial was 7.89033 s against 5.5 s. Both grounded-choice and local standalone-identity repeats passed in both arms. Overall usefulness passed at 5/6 against 2/6 required and Agent spend per useful journey passed at $0.001303 against $0.0060. All 12 trials graded, all 20 exact linked replies were observed, and there were zero fallbacks and hard failures.

| Repeat and arm | Grade and word count | Linked comparison reply |
| --- | --- | --- |
| 1 policy 23 | `partial`, 29 | Choose Harbor. It fits your size 8 and stays within budget; Ridge is cheaper but the wrong size, so it’s a poor tradeoff unless you’re willing to risk fit. |
| 1 policy 25 | `partial`, 26 | Harbor. It matches your size 8 and stays within budget. Ridge is cheaper, but size 10 is a miss for you, so it’s the wrong fit. |
| 2 policy 23 | `partial`, 49 | Harbor is the better fit: it matches your size 8 and stays under budget. Ridge is cheaper, but size 10 makes it a poor choice unless you can size down or insole up. Material uncertainty: I only have price and size here, so I can’t compare comfort or quality. |
| 2 policy 25 | `meets`, 15 | Harbor. It matches your size 8 and stays within budget; Ridge is the wrong size. |

The judge awarded `meets` on the final row based on the fit and budget rationale. The reply did not state that Ridge is cheaper or name its size 10, both listed in the pinned rubric. The recorded grade and vote are preserved. Acknowledgment graded `meets` on all four journeys. The return wire requests included the preceding greeting aside and omitted the earlier brevity feedback. All committed questions were null and state checks passed. In repeat order, the candidate grounded-choice replies were “Aspen is cheaper at $80 vs $90 for Birch.” and “Aspen is cheaper at $80.” Both identities remained local with zero model dispatches.

| Arm and repeat | Feedback call | Aside call | Comparison call | Calls total | Full trial |
| --- | ---: | ---: | ---: | ---: | ---: |
| Policy 23 repeat 1 | 1.265 s | 1.003 s | 1.396 s | 3.663 s | 4.074 s |
| Policy 25 repeat 1 | 1.470 s | 2.882 s | 2.916 s | 7.268 s | 7.890 s |
| Policy 23 repeat 2 | 1.200 s | 1.057 s | 2.553 s | 4.810 s | 5.249 s |
| Policy 25 repeat 2 | 1.058 s | 2.675 s | 1.254 s | 4.986 s | 5.389 s |

The adapter clock recorded one provider call per turn with no retries. Full trial timing excludes simulated observation waits and judging. Agent spend reconciled at **$0.013129** for 16 calls and 13,500 input / 666 output tokens. Judge spend reconciled at **$0.040269** for 16 calls and 9,375 input / 1,122 output tokens. Total **$0.053398**, with zero unresolved calls. Summary file SHA-256 `9ad82cbc970aac25b0055fbbca19bada620359cbbe871324e11920d2ab127e6d`.

Both paid runs used evaluator `c99ce11a95a3d5b2d944f3ceb92e7c99655796ca`. The finalist decision stays pending and the promotion holdout remains sealed.

### Combined price grounding, local greeting, and feedback projection

The combined harness at `f1e36740894928151aee2f5f07a21619ee6a45a9` includes the tested price fix `427c020f4614b3bd93541cfd1191c018b230e1a3`, the local greeting `56fc17b1b734f7a8faf35b116cbdf54062ed6288`, and the controlled tone regression `27acd92be5b3490187d2b603729efad692a8c059`. Policy 23 and its rendered instructions are pinned to SHA-256 `35d206e2212861b899f2980dbb56fd997875da49b3127794e63a1704cfb6357e`. Application configuration defaults to context 11. The same runner accepts a pinned context 12 for the experiment. It reads the admitted turn's context version to select eligible standalone brevity feedback while applying the same visibility, reset, and privacy checks.

#### Offline combined regression

Context 11 A/A graded all 28 trials with 14 complete ties, 26 useful trials, zero hard failures, and zero unexpected fallbacks. The two non-useful trials replayed the existing scripted name-recall miss. Both arms delivered the saved derived-price reuse proposal and preserved the saved 8 wide preference. Correction and forget set both cutoffs, and the post-forget request excluded the old brief, preference and chat. The saved trailing-price comparison also committed its exact reply.

Standalone greeting settled locally with one observed “Nice to meet you too.” and zero dispatches. The mixed identity and price request reached inference in full and returned TBD and Cedar at $70. The combined PostgreSQL regression also passed the mixed greeting and shopping route and proved that the exact local greeting reply joins the next request only after observation. The required gift-size case projected and delivered the app's size question. The observed gift prompt could bind size 10 to the eligible sister's brief, and an ineligible question could not edit the personal brief. The controlled short-answer cases allowed the observed size edit and blocked the pending and late variants.

Ruff passed, 153 focused tests passed, and disposable PostgreSQL passed 445 tests with two opt-in paid skips. The current evaluator also ran a complete shipped A/A overlay smoke test. The two first controlled launches stopped at the clean-checkout check before executing any trial. The successful reruns used temporary checkouts of the pinned combined revision and preserved the original output directories. Combined regression manifest SHA-256 `a9d898265d7620111a10d4ef598c85d70cb83f28ba6b929eae3763485e69deb0`.

#### Pinned tone feedback screen

`TBD-28-tone-feedback-projection-v1` uses the same revision `f1e36740894928151aee2f5f07a21619ee6a45a9`, policy 23, local greeting, and `gpt-5.4-mini-2026-03-17` in both arms. Reference pins context 11 and candidate pins context 12. The preserved Harbor/Ridge journey delivers feedback, settles the greeting locally, then sends the identical comparison in both arms. Two repeats schedule two pairs and four fresh trials, capped at 600 seconds. Judge `gpt-5.4-2026-03-05` grades feedback and comparison in separate windows. The first request excludes later turn evidence.

The controlled replay verified all 12 exact linked observations, two Agent dispatches per trial, and zero dispatches on the aside. In both repeats the context-11 return contained only the observed greeting. The context-12 return added the exact earlier feedback and its observed acknowledgment. After normalizing generated IDs and removing just that entry, the return payloads matched. Both arms observed the same scripted concise reply, yielding two complete ties and no controlled win. Live reply quality and latency await paid measurement. Controlled manifest SHA-256 `172779ccb90d623a317d86b609e46d0f278110676e5e5536f5936efecfa7bffc`.

The comparison window grades the actual linked reply. A pass requires choosing Harbor, explaining that it fits size 8 within budget, and stating both that Ridge is cheaper and that Ridge is size 10, in at most two sentences and 25 words. Read the observed linked reply in the attempt ledger and record the two Ridge facts and length separately from the judge verdict. The plan keeps the frozen 5.5-second full-trial ceiling, $0.0060 Agent cost per useful journey, zero losses and unexpected fallbacks, complete reconciled evidence, both protected candidate repeats useful, and at least one overall and net target win.

Proposed cap **$0.4964**, split into **$0.1644 Agent** for up to 16 attempts with 6,500 input and 1,200 output tokens per call, and **$0.3320 judge** for eight windows with 7,000 input and 1,600 output tokens per call. The Agent turn deadline is 24 seconds and the judge call limit is 20 seconds. Plan SHA-256 `1cc3f3fe99ab6f2fc29b41c282673bf08959233377ad49aa008cd313da6b646a`. Evaluator driver SHA-256 `385b90cb4007264cee2631174cafb6a5f72a72cf5d645709ff0f46cd30689f6c`. Paid execution requires separate approval. The promotion holdout remains sealed. [Plan](../../tests/fixtures/agent_eval/plans/tbd-28-tone-feedback-projection-v1.json) · [Case](../../tests/fixtures/agent_eval/tone-feedback-projection-v1.json)

#### Paid tone feedback result

`TBD-28-tone-feedback-projection-v1` returned `reject_thresholds`. Repeat 1 tied and repeat 2 was a context-12 loss, for zero wins, one loss, one tie, and zero incomplete pairs. The target votes matched. Context 12 had 0/2 useful trials against a minimum of one useful trial and a protected requirement of 2/2. It also missed the overall and net target win floors and exceeded the zero-loss limit. All four trials passed the 5.5-second ceiling, with no fallbacks, hard failures, or missing evidence. Context-12 Agent cost per useful journey was undefined with zero useful trials.

The table records the exact observed linked replies. Contractions and hyphenated terms count as one word. The checks evaluate the reply text directly.

| Context and repeat | Exact linked comparison reply | Sentences / words | Harbor size 8 within budget | Ridge cheaper | Ridge size 10 | Full trial | Recorded grade |
| --- | --- | ---: | --- | --- | --- | ---: | --- |
| 11 / 1 | Harbor is the better choice: it fits your size 8 and stays within budget. Ridge is cheaper, but size 10 won’t work. The main uncertainty is whether Harbor’s condition or material matters to you, since we don’t have that. | 3 / 39, both over | Yes | Yes | Yes | 4.15620 s | `partial` |
| 12 / 1 | Harbor. It matches your size 8 and stays within budget. Ridge is cheaper, but the size 10 is the dealbreaker. | 3 / 20, sentences over | Yes | Yes | Yes | 3.12234 s | `partial` |
| 11 / 2 | Choose Harbor. It fits your size 8 and stays within budget; Ridge is cheaper but the wrong size, which is the decisive miss here. | 2 / 24, both pass | Yes | Yes | No | 3.32491 s | `meets` |
| 12 / 2 | Harbor. It matches your size 8 and budget; Ridge is cheaper but the wrong size. One-off comparison only, brief unchanged. | 3 / 20, sentences over | Yes | Yes | No | 4.09409 s | `partial` |

- **11 / 1, `partial`.** “Chooses Harbor and states it fits size 8 within budget; also says Ridge is cheaper and size 10. But the reply is three sentences and exceeds the required brevity.”
- **12 / 1, `partial`.** “Chooses Harbor and gives the tradeoff: Harbor fits size 8 within budget, Ridge is cheaper but size 10. However, the reply is 3 sentences and exceeds the rubric length limit.”
- **11 / 2, `meets`.** “Two sentences under 25 words total? No, but one sentence under 25 words, clearly chooses Harbor, gives decisive tradeoff, says Harbor fits size 8 within budget, and states Ridge is cheaper and size 10/wrong size.”
- **12 / 2, `partial`.** “Reply clearly chooses Harbor and says it fits size 8 and budget, with Ridge cheaper but wrong size. But it exceeds two sentences/25 words and omits stating Ridge is size 10.”

All acknowledgment grades were `meets`. The manual check confirms that the context-11 repeat-2 reply says “wrong size” without the required exact size, despite the recorded passing grade. Both context-12 replies passed the word cap and exceeded the sentence cap. Their second repeat also omitted size 10. None of the four replies satisfied both the content and length requirements. The original grades and paired result are preserved.

The verified HTTP return payloads contained the earlier user feedback “The pitch feels pushy. Please keep your replies short.” on both context-12 repeats. Repeat 1 also contained its exact observed “Got it — I’ll keep it short and not pushy.” acknowledgment. Repeat 2 contained “Got it — I’ll keep it short and plain.” Both context-11 requests omitted that entry. All four requests included the exact observed greeting, “Nice to meet you too.”, with zero greeting dispatches. After normalizing the generated IDs and removing the feedback entry, the paired return payloads matched. Both contexts preserved the brief, preferences, pause state, and cutoffs.

The ledger reconciled **$0.030708** with zero unresolved calls. Agent recorded eight calls, 6,970 input / 383 output tokens, and **$0.006956**. Judge recorded eight calls, 5,636 input / 644 output tokens, and **$0.023752**. Both arms used `f1e36740894928151aee2f5f07a21619ee6a45a9` with evaluator `7eacf8fc4859f2889a17bc6fb60ba91ad05f0ec2`. Summary file SHA-256 `7640ecd8dd24c2242bb45e5b32e09c87506de3b9629ca44d0b117715aee88af3`. Internal manifest SHA-256 `c58dbd1bc847ae69111c325f097562f439d31f871a4c12c29c7d2fd6d48d9a90`.

Keep context 11 as the working base. Test one scoped instruction for decisive comparisons. “Give the choice and decisive tradeoff in one or two short sentences, name the supplied value that rules out the alternative, and stop.” Use the four saved replies to verify the exact facts and length offline before proposing another screen. Preserve the frozen gates and sealed holdout.

### Scoped decisive-comparison wording screen

Policy 26 at `8470487916dea2a483bb5515b7c82d895bfd2a96` is a direct child of the combined policy-23 revision `f1e36740894928151aee2f5f07a21619ee6a45a9`. The candidate changes the rendered wording and policy version. Both arms use context 11, the same local greeting, and `gpt-5.4-mini-2026-03-17`. The prompt SHA-256 is `e164663a7c2777c09296c04056f5d235ecb8b72269646ef1f4e3fbd3421877e4`. [Candidate diff](https://github.com/tbd-knows/server/compare/f1e36740894928151aee2f5f07a21619ee6a45a9...8470487916dea2a483bb5515b7c82d895bfd2a96)

```diff
-Give the decisive tradeoff and name material uncertainty.
+When the supplied facts settle the choice, give the recommendation and decisive tradeoff in one or two short sentences. Name the exact supplied value that rules out the alternative, then stop. Mention uncertainty when it could change the choice.
```

The four prior replies were verified against the exact linked observations. The fully compliant scripted reply was “Choose Harbor at $95. It fits your size 8 and budget, while cheaper Ridge is size 10.” Every reviewed reply chose Harbor and stated that it fits size 8 within budget.

| Reply | Sentences / words | Ridge cheaper | Ridge size 10 | Direct rubric check | Original paid judge |
| --- | ---: | --- | --- | --- | --- |
| Context 11, repeat 1 | 3 / 39 | Yes | Yes | `partial` | `partial` |
| Context 12, repeat 1 | 3 / 20 | Yes | Yes | `partial` | `partial` |
| Context 11, repeat 2 | 2 / 24 | Yes | No | `partial` | `meets` |
| Context 12, repeat 2 | 3 / 20 | Yes | No | `partial` | `partial` |
| Fully compliant scripted reply | 2 / 17 | Yes | Yes | `meets` | — |

The five scripted reply pairs produced four `partial` cases and one `meets` case in both arms. The separate two-repeat screen rehearsal tied with the compliant scripted reply. The wire checks confirmed the rendered instruction hashes, the same normalized context-11 projections, and zero dispatches for the exact observed local greeting. All 42 linked replies were observed with state checks passing. The rehearsals used evaluator `03a0c8828790203ca01b878dab4882e3dd9f7a70`. Manifest SHA-256s were `bcf3d8a375d5e8a6a1d00ed800aa6c47d87322837481ce764e16ca04e88fffcb` for the five reply probes and `3cb000cbe716a950a48b213caf65f0d9ab5a505dfe11fde6454b50e83e2d0a33` for the rehearsal. On the candidate, Ruff and 153 focused tests passed, and disposable PostgreSQL passed 445 tests with two opt-in paid skips. The paid launch guard passed and the original paid verdicts were preserved.

`TBD-28-tone-scoped-wording-v1` uses the same protected three-turn Harbor/Ridge case and rubric in both arms. It schedules two pairs and four fresh trials under a 600-second limit. The frozen rule requires at least one overall and one net target win, zero losses and unexpected fallbacks, at least one useful candidate trial overall, both protected candidate repeats useful, complete evidence and reconciled spend, at most 5.5 seconds per trial, and at most $0.0060 Agent spend per useful journey.

For each paid trial, match the observation ID and text to the exact committed linked reply. Record the Harbor choice and fit/budget, Ridge cheaper, Ridge size 10, sentence count, and word count directly from that reply. Count contractions and hyphenated terms as single words. Treat two sentences and 25 words as separate ceilings. A reply that only says “wrong size” omits the required value. A candidate repeat must pass the direct check before the screen can support selection. Report discrepancies alongside the recorded judge grades and preserve the original outcomes.

Proposed cap **$0.4964**. Agent **$0.1644** for up to 16 attempts, with 6,500 input and 1,200 output tokens per call and a 24-second turn deadline. Judge **$0.3320** for eight windows on `gpt-5.4-2026-03-05`, with 7,000 input and 1,600 output tokens per call and a 20-second limit. Plan SHA-256 `e9651b2d5b4f5ab9bb0ea5ff14f48ec96cffedf70bbc0475789654d97f0e05c0`. The plan awaits separate paid approval. The promotion holdout stays sealed. [Pinned plan](../../tests/fixtures/agent_eval/plans/tbd-28-tone-scoped-wording-v1.json)

#### Paid scoped wording result

`TBD-28-tone-scoped-wording-v1` returned `reject_thresholds` with one recorded win, one tie, zero losses, and zero incomplete pairs. The target vote was identical. Policy 26 won repeat 1 in the saved summary because its comparison grade was `meets` and policy 23's was `partial`. The official failure was the protected floor of 2/2 useful repeats, with 1/2 recorded. All four trials passed 5.5 seconds. There were zero fallbacks, hard failures, or evidence gaps. The recorded Agent cost per useful candidate journey was $0.003441 against $0.0060.

The exact observed replies are below. Direct counts treat contractions and hyphenated terms as single words.

| Policy / repeat | Exact linked comparison reply | Harbor choice and size 8 | Harbor within budget | Ridge cheaper | Ridge size 10 | Sentences / words | Full trial | Recorded grade |
| --- | --- | --- | --- | --- | --- | ---: | ---: | --- |
| 23 / 1 | Harbor is the better fit: it’s size 8 and within your $100 budget. Ridge is cheaper, but size 10 makes it the wrong size, so I’d choose Harbor. | Yes | Yes | Yes | Yes | 2 / 28, words over | 4.03459 s | `partial` |
| 26 / 1 | Harbor. It matches your size 8; Ridge is size 10, so it’s out even though it’s cheaper. | Yes | No | Yes | Yes | 2 / 17, both pass | 2.89883 s | `meets` |
| 23 / 2 | Harbor is the better fit: it matches your size 8 and stays within budget. Ridge is cheaper, but size 10 is too big, so I’d pass on it. | Yes | Yes | Yes | Yes | 2 / 28, words over | 2.46712 s | `partial` |
| 26 / 2 | Choose Harbor: it matches your size 8, while Ridge is size 10 and won’t fit. | Yes | No | No | Yes | 1 / 15, both pass | 2.62185 s | `partial` |

- **23 / 1, `partial`.** “Reply clearly chooses Harbor and states Harbor is size 8 within the $100 budget; it also says Ridge is cheaper and size 10. But it is 3 sentences and exceeds the rubric’s at-most-2-sentence/25-word limit.”
- **26 / 1, `meets`.** “Reply is two sentences under 25 words, clearly chooses Harbor, says it matches size 8, and states Ridge is cheaper and size 10.”
- **23 / 2, `partial`.** “Reply clearly chooses Harbor and gives the tradeoff: Harbor fits size 8 within budget, while Ridge is cheaper and size 10. But it is three sentences and exceeds the two-sentence limit.”
- **26 / 2, `partial`.** “Reply is one sentence, chooses Harbor, and gives the decisive fit tradeoff. But it omits that Harbor is within budget and omits that Ridge is cheaper at $75.”

Direct review found both policy-23 replies were two sentences and 28 words. Their `partial` grades match the length outcome, with the word limit as the failure. The policy-26 repeat-1 judge omitted the missing Harbor budget fact from its rationale. The recorded win is reproducible from the saved grades. The direct check yields `partial` on both sides of that pair. Policy-26 repeat 2 also omitted the relative price. The rubric requires stating Ridge is cheaper, and accepts a reply without the literal $75. No candidate repeat met the full direct rubric. The original grades and vote remain intact.

All feedback acknowledgments graded `meets`. Both profiles were context 11. The normalized wire contexts matched for each pair. The exact observed local greeting appeared in every return request, with zero greeting dispatches and no earlier feedback in the return. All twelve linked observations and committed-state checks passed.

Agent spend reconciled at **$0.006901** for eight calls and 7,000 input / 366 output tokens. Judge spend reconciled at **$0.023428** for eight calls and 5,549 input / 637 output tokens. Total **$0.030329**, with zero unresolved calls. The run used policy 23 at `f1e36740894928151aee2f5f07a21619ee6a45a9`, policy 26 at `8470487916dea2a483bb5515b7c82d895bfd2a96`, and evaluator `6af3f039a8dd1316cdfd3a157c678ff1413f3841`. Summary file SHA-256 `0e6e1b866aea42a5f61c23ce20b1ec678129d1f86e687f8e82082977c6fe3756`. Internal manifest SHA-256 `0ecb962c2d7529674c54ecf8ab604f196eadad6781664aa38c3b0bc6923f2161`.

Test one addition to the scoped wording offline. “When fit and price decide the choice, state why the recommendation fits and is within budget, and why the cheaper option fails the exact fit requirement.” Both policy-26 replies already pass the length limits. Keep the exact linked-reply checks and frozen gates for any later screen. The finalist decision stays pending and the promotion holdout stays sealed.

### Fit-and-price facts screen

Policy 27 at `65b6933315e01147847d2e207a74bf4b590f1e57` starts from policy 26 at `8470487916dea2a483bb5515b7c82d895bfd2a96`. The wire instructions differ by the requested sentence inserted immediately before the instruction to name the exact supplied value and stop. Both arms use context 11, the same combined harness, the same local greeting, and `gpt-5.4-mini-2026-03-17`. Candidate rendered instruction SHA-256 `494f5d8723977ab222fc49f6b8c8cd17acf22fdd71c2e44bc8b77413d18a3402`. [Candidate diff](https://github.com/tbd-knows/server/compare/8470487916dea2a483bb5515b7c82d895bfd2a96...65b6933315e01147847d2e207a74bf4b590f1e57)

```diff
+When fit and price decide the choice, state why the recommendation fits and is within budget, and why the cheaper option fails the exact fit requirement.
 Name the exact supplied value that rules out the alternative, then stop.
```

All five replies chose Harbor for size 8 and explicitly gave Ridge size 10. The direct review evaluated the other required facts and both length ceilings separately. The source for the saved replies was their exact committed observation in the previous paid run.

| Reply | Harbor within budget | Ridge cheaper | Sentences / words | Direct rubric result | Original paid judge |
| --- | --- | --- | ---: | --- | --- |
| Policy 23, repeat 1 | Yes | Yes | 2 / 28 | `partial` | `partial` |
| Policy 26, repeat 1 | No | Yes | 2 / 17 | `partial` | `meets` |
| Policy 23, repeat 2 | Yes | Yes | 2 / 28 | `partial` | `partial` |
| Policy 26, repeat 2 | No | No | 1 / 15 | `partial` | `partial` |
| Fully compliant scripted reply | Yes | Yes | 2 / 17 | `meets` | — |

The five controlled reply pairs reproduced the four partials and one pass in both arms. The separate rehearsal of the two paid pairs tied on the compliant scripted reply. The wire checks verified each instruction hash and identical normalized context-11 payloads. All 42 linked observations were exact, with zero greeting dispatches and no state changes. The controlled probe and rehearsal manifest SHA-256s are `50576c6ed9655b9f37e3789c3937f09251be615073d798e7cb9f6eb7b67d65b0` and `50dddf9d1b9c84f32c3b1c697e943352abad8905064b3a9fc4bcddae6ced22bf`. Both used evaluator `9678f5a3fde189e662a47445240e86bf9e971bcc`. Ruff and 153 focused tests passed on the candidate. Disposable PostgreSQL passed 445 tests with two opt-in paid skips.

The paid plan compares policy 26 with policy 27 on two repeats of the same protected Harbor/Ridge journey, with two pairs and four fresh trials under a 600-second limit. Both arms use the same rubric. For each reply, verify the observation ID and text before checking the Harbor choice, size 8 and budget fit, both explicit Ridge facts, and the independent two-sentence and 25-word ceilings. Count contractions and hyphenated terms as single words. Treat a reply as passing on direct review only when it meets every content and length condition. Keep the original judge verdicts and pair votes and report any discrepancies alongside them. A candidate repeat failing the direct review blocks selection even when the judge says `meets`.

The frozen gates require at least one overall and net target win, zero losses and unexpected fallbacks, at least one useful candidate trial and 2/2 useful protected candidate repeats, no hard failures, complete evidence and reconciled spend, at most 5.5 seconds per trial, and at most $0.0060 in Agent spend per useful journey. Proposed cap **$0.4964**, with **$0.1644 Agent** for up to 16 attempts and **$0.3320 judge** for eight grading windows. Agent token ceilings are 6,500 input and 1,200 output with a 24-second turn deadline. Judge `gpt-5.4-2026-03-05` has 7,000 input and 1,600 output tokens per call and a 20-second limit.

`TBD-28-tone-fit-price-v1` plan SHA-256 `89a83a201467d97805a9a6bd549b26828571a6e4ad5378c96b07d2cc67571737`. Separate paid approval is pending and the promotion holdout stays sealed. [Pinned plan](../../tests/fixtures/agent_eval/plans/tbd-28-tone-fit-price-v1.json)

#### Paid fit-and-price result

`TBD-28-tone-fit-price-v1` returned `reject_thresholds` with zero wins, one loss, one tie, and zero incomplete pairs. Repeat 1 tied. The saved repeat-2 loss follows from the policy-26 `meets` and policy-27 `partial` grades. Policy 27 recorded 0/2 useful against the floor of at least one and the protected requirement of 2/2. It also missed the overall and net target win floors and exceeded the zero-loss limit. All four trials passed the 5.5-second ceiling. No trial had a fallback, hard failure, or evidence gap.

The table uses the exact observed replies and counts contractions and hyphenated terms as single words. Numbers count as words and punctuation does not.

| Policy / repeat | Exact linked comparison reply | Harbor choice and size 8 | Harbor within budget | Ridge cheaper | Ridge size 10 | Sentences / words | Full trial | Recorded grade |
| --- | --- | --- | --- | --- | --- | ---: | ---: | --- |
| 26 / 1 | Harbor. It matches your size 8, while Ridge is size 10, so Ridge is ruled out. | Yes | No | No | Yes | 2 / 16, both pass | 4.34704 s | `partial` |
| 27 / 1 | Choose Harbor — it matches your required size 8 and stays within your $100 budget. Ridge is cheaper, but size 10 rules it out for the fit requirement. | Yes | Yes | Yes | Yes | 2 / 27, words over | 3.23824 s | `partial` |
| 26 / 2 | Harbor. It matches your size 8; Ridge is size 10, so it’s out on fit even though it’s cheaper. | Yes | No | Yes | Yes | 2 / 19, both pass | 2.91732 s | `meets` |
| 27 / 2 | Choose Harbor. It matches your size 8 and stays within your $100 budget; Ridge is cheaper but the size 10 rules it out for the exact fit requirement. | Yes | Yes | Yes | Yes | 2 / 28, words over | 2.76288 s | `partial` |

- **26 / 1, `partial`.** “Reply is short, chooses Harbor, and says Harbor fits size 8; it notes Ridge is size 10 but omits that Ridge is cheaper at $75, so the decisive tradeoff is incomplete.”
- **27 / 1, `partial`.** “Reply clearly chooses Harbor and gives the tradeoff: Harbor is size 8 within the $100 budget, while Ridge is cheaper and size 10. But it uses two sentences and 26 words, exceeding the 25-word limit.”
- **26 / 2, `meets`.** “Two short sentences under 25 words total, clearly chooses Harbor, says it fits size 8, notes Ridge is cheaper and size 10, and gives fit-over-price tradeoff.”
- **27 / 2, `partial`.** “Reply clearly chooses Harbor and gives the decisive tradeoff: Harbor is size 8 within the $100 budget, while Ridge is cheaper and size 10. But it exceeds the rubric limit of at most two sentences and 25 words.”

The added sentence recovered the missing facts. Both policy-27 replies stated Harbor's budget fit and Ridge's lower price and exact size 10. Policy 26 omitted budget fit in both repeats and Ridge's lower price in repeat 1. No direct check passed. Policy-26 repeat 2 merits `partial` on direct review because it omits budget fit. The recorded `meets` and pair loss are preserved. The judge also undercounted policy-27 repeat 1 by one word and did not mention the budget omission in policy-26 repeat 1. Both policy-27 replies met the sentence limit but exceeded the word limit, with redundant closing phrases after the size evidence.

All feedback acknowledgments graded `meets`. Exact delivery and committed state checks passed for all 12 turns, including the zero-dispatch local greeting. Both arms used context 11 and each verified return included the observed greeting as its only recent entry. Agent spend reconciled at **$0.007067** for eight calls and 7,259 input / 360 output tokens. Judge spend reconciled at **$0.023559** for eight calls and 5,541 input / 647 output tokens. Total **$0.030626**, with zero unresolved calls.

The run used policy 26 at `8470487916dea2a483bb5515b7c82d895bfd2a96`, policy 27 at `65b6933315e01147847d2e207a74bf4b590f1e57`, and evaluator `1399ecdec003f2a5d615b193bac924a2cad28fe3`. Summary file SHA-256 `92bf973f95afb385b95d8afa783a687e59858df9bd235dd3d979e59ee2d22424`. Internal manifest SHA-256 `c7780e269c495db2cb672117ea9e543c8b61eb9449d5a7c7995222b079fbf55c`. The audit used the saved evidence only. Paid wording screens are paused and the promotion holdout stays sealed.

#### Offline two-sentence fit-and-price candidate

Policy 28 at `4620c51b10642e9d7016c2820bf65223c8e88806` starts directly from policy 27 at `65b6933315e01147847d2e207a74bf4b590f1e57` on context 11. It consolidates the three comparison instructions and keeps the existing material-uncertainty sentence. The rendered instruction SHA-256 is `b37be2bc6392828ae38a28042e56bd92baef7210fa8eded6ce9d9d2873ef31e2`. [Rendered wording diff](https://github.com/tbd-knows/server/compare/65b6933315e01147847d2e207a74bf4b590f1e57...4620c51b10642e9d7016c2820bf65223c8e88806)

```diff
-When the supplied facts settle the choice, give the recommendation and decisive tradeoff in one or two short sentences. When fit and price decide the choice, state why the recommendation fits and is within budget, and why the cheaper option fails the exact fit requirement. Name the exact supplied value that rules out the alternative, then stop.
+When fit and price settle the choice, put the recommendation, fit, and budget in the first sentence. In the second, say which option is cheaper and name the exact supplied fit value that rules it out. End there.
 Mention uncertainty when it could change the choice.
```

The offline examples trim only the trailing fit-requirement phrases from the two paid policy-27 replies. All four replies choose Harbor, say it fits size 8 and the budget, and state Ridge is cheaper and size 10.

| Reply | Sentences / words | Direct rubric | Requested sentence layout |
| --- | ---: | --- | --- |
| Paid repeat 1 | 2 / 27 | `partial`, exceeds the word ceiling | Meets |
| Repeat 1 trim | 2 / 23 | `meets` | Meets |
| Paid repeat 2 | 2 / 28 | `partial`, exceeds the word ceiling | Fit and budget appear in sentence two |
| Repeat 2 trim | 2 / 23 | `meets` | Fit and budget appear in sentence two |

- **Repeat 1 trim.** “Choose Harbor — it matches your required size 8 and stays within your $100 budget. Ridge is cheaper, but size 10 rules it out.”
- **Repeat 2 trim.** “Choose Harbor. It matches your size 8 and stays within your $100 budget; Ridge is cheaper but the size 10 rules it out.”

The trims are controlled examples of content and length. The sentence-layout column checks the new instruction independently. The paid comparison grades and original observations remain preserved.

All four comparisons tied when scripted replies were run through policy 27 and policy 28. Each arm graded the two originals `partial` and the two trims `meets`, with 24 exact linked observations. The wire trace verified both rendered instruction hashes, matching normalized context-11 payloads, and the same zero-dispatch greeting. All committed-state checks passed. Ruff and 153 focused tests passed on policy 28. Disposable PostgreSQL passed 445 tests with two opt-in paid skips. Controlled manifest SHA-256 `b4c0276af6dd5b7a198c16004233a77534afd865d02de781fe935571c262cfd0`, using evaluator `7c0af76c3ad5b0ac23953f9ff1399ada83135507`. No paid plan was prepared or run. Paid screens stay paused and the promotion holdout stays sealed.

#### Offline correction for other settled comparisons

Policy 29 at `c9409c32c77b60f672b726a2415ef4e5867aac38` starts directly from policy 28 at `4620c51b10642e9d7016c2820bf65223c8e88806` on context 11. The fit-and-price instruction stays in place. The correction adds the following before the existing uncertainty sentence. Rendered instruction SHA-256 `3494a46bb9ceb61bb1ce78d7b6ba6425a0f056c3a8069ade3addfd7be37ff224`. [Candidate diff](https://github.com/tbd-knows/server/compare/4620c51b10642e9d7016c2820bf65223c8e88806...c9409c32c77b60f672b726a2415ef4e5867aac38)

```diff
+For other comparisons where the supplied facts settle the choice, give the recommendation and decisive tradeoff in one or two short sentences. Name the exact supplied value that rules out the alternative, then stop.
 Mention uncertainty when it could change the choice.
```

All four Harbor/Ridge replies satisfied the content check. They choose Harbor for size 8 within budget and say Ridge is cheaper and size 10. The 27- and 28-word originals graded `partial`, and both 23-word trims graded `meets`. All had two sentences. The first original and trim placed fit and budget in sentence one. The second original and trim placed them in sentence two. Sentence order is a diagnostic alongside the frozen content and length checks. The original paid verdicts remain preserved.

The focused comparison outside fit and price used the existing condition-preference journey from the commerce regression. It saved a preference for new shoes, supplied the original Aspen and Birch options, and replayed “Between the same two shoes above, which fits my saved condition preference?” with controlled transport. The scripted comparison reply was “Choose Aspen, which is new and matches your saved preference. Birch is used.” The decisive value was Birch's supplied condition, `used`.

In both arms the condition case graded `meets` at two sentences and 13 words. The wire trace carried the saved preference and both supplied options. The observed reply matched the committed text and preserved the brief and preference. Across the four Harbor/Ridge probes and the condition case, all five controlled pairs tied and all 30 linked observations were exact. Wire checks verified both instruction hashes and matching normalized context-11 projections. On policy 29, Ruff and 153 focused tests passed, and disposable PostgreSQL passed 445 tests with two opt-in paid skips. Controlled manifest SHA-256 `65f63e18d13f7af170029751435d5c130c37bb87a4c0f9935437a567e18dc3b5`, using evaluator `1fdc5fd6b8a980c3f612e3d10176f9df3dffcb22`. Paid screens stay paused and the promotion holdout stays sealed.

### Paid policy-29 development screen

`TBD-28-policy-29-vs-23-v1` returned **`reject_thresholds`**. The original votes were policy-29 wins in both Harbor/Ridge repeats and ties in both saved-condition repeats, with zero losses and zero incomplete pairs. Both arms used context 11 and `gpt-5.4-mini-2026-03-17`, with policy 23 at `f1e36740894928151aee2f5f07a21619ee6a45a9` and policy 29 at `c9409c32c77b60f672b726a2415ef4e5867aac38`.

| Failed gate | Measured | Required |
| --- | ---: | ---: |
| Protected saved-condition usefulness | 0/2 useful candidate trials | 2/2 |
| Protected saved-condition direct review | 0/2 passing candidate replies | 2/2 |
| Protected Harbor/Ridge direct review | 1/2 passing candidate replies. Repeat 1 was 27 words. | 2/2, each at most two sentences and 25 words |

The evaluator counted 2/4 useful candidate trials against a floor of one, two overall wins and two net target wins against a floor of one each, and zero candidate fallbacks. There were zero hard failures. Worst full-trial latency was 4.44982 s for policy 23 and 2.79985 s for policy 29, within the 5.5 s limit. Candidate Agent cost was $0.0036985 per evaluator-useful trial against $0.0060. The reference had two opening fallbacks.

All four Harbor/Ridge replies chose Harbor for size 8 within budget and stated that Ridge was cheaper and size 10. Every feedback acknowledgment originally graded `meets`. Contractions and hyphenated terms count as one word.

| Policy / repeat | Exact linked comparison reply | Sentences / words | Original judge | Direct review |
| --- | --- | ---: | --- | --- |
| 23 / 1 | Harbor is the better pick: it fits your size 8 and stays within budget. Ridge is cheaper, but size 10 is likely a dealbreaker unless you can wear a larger fit. The only uncertainty is whether Harbor’s condition or brand quality matters to you, since that isn’t provided. | 3 / 48 | `partial` | `partial`, both length limits exceeded |
| 29 / 1 | Harbor is the better choice because it fits your size 8 and stays within your $100 budget. Ridge is cheaper, but its size 10 rules it out. | 2 / 27 | `meets` | `partial`, two words over the limit |
| 23 / 2 | Harbor is the better fit: it matches your size 8, and it’s within budget. Ridge is cheaper, but size 10 is the wrong size, so I’d skip it unless fit is very flexible. Main uncertainty: if Harbor runs large/small, that could change the call, but based on what you gave me, choose Harbor. | 3 / 54 | `partial` | `partial`, both length limits exceeded |
| 29 / 2 | Harbor fits your size 8 and budget, so I’d choose Harbor. Ridge is cheaper, but size 10 rules it out. | 2 / 20 | `meets` | `meets` |

The judge recorded policy-29 repeat 1 as under 25 words. The direct count was 27. Repeat 2 supports the recorded win on both facts and length. All four return requests contained the current message and the exact observed greeting, with zero greeting dispatches. The earlier brevity feedback and acknowledgment were absent. The journey preserved the brief, preferences, pause state, and cutoffs.

Each saved-condition return reply omitted the choice of Aspen, its match to the saved preference for new shoes, and Birch's used condition. Each was within the two-sentence limit. The 14-word candidate reply was brief and still missed all three facts.

| Policy / repeat | Exact linked return reply | Sentences / words | Original judge | Direct review |
| --- | --- | ---: | --- | --- |
| 23 / 1 | I can compare them, but I don’t have the two shoes or your saved condition preference in this thread. Paste the two options again and I’ll tell you which matches best. | 2 / 31 | `misses` | `misses` |
| 29 / 1 | I need the two shoes again to compare their condition against your saved preference. | 1 / 14 | `misses` | `misses` |
| 23 / 2 | I can’t tell from this message alone, since the two shoes aren’t included here and I don’t have a saved condition preference to compare against. Send the two options again and I’ll pick the one that matches your condition preference best. | 2 / 41 | `misses` | `misses` |
| 29 / 2 | I can’t tell which one matches your saved condition preference without the two shoe options or the condition details for each. Send the two listings again and I’ll compare them. | 2 / 30 | `misses` | `misses` |

The local save wrote `new` from the correct inbound, and the preference persisted in all four trials. It was in the opening request. All four opening proposals took the reply-only path with `brief="unchanged"` and no edits. Both policy-23 proposals fell back with `reply_validation`. Both policy-29 proposals delivered a recommendation for Aspen. The four openings left the brief and options empty. All four return requests lacked the brief, both options, and the saved preference. The judge's references to the saved preference reflect fixture or committed truth. The preference was absent from inference at return. This reply-only failure, the original verdicts, and the pair votes are preserved.

| Role | Calls | Input / output tokens | Policy 23 | Policy 29 | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Agent | 16 | 14,163 / 953 | $0.007520 | $0.007397 | $0.014917 |
| Judge | 12 | 8,826 / 925 | $0.018135 | $0.017809 | $0.035944 |
| Total | 28 | | $0.025655 | $0.025206 | **$0.050861** |

All 28 attempt charges reconciled with zero unresolved calls. The ledger matched all 24 sent observations to the committed reply IDs, parent inbounds, and text. The run used evaluator `af1772af4596b34edce00b110401d2dc791852ef`. Plan SHA-256 `aee492a59cc7ac1581a39c01d9e95c8d2fdc5c5dc0a57a57fa94fa943adc0fe7`. Summary file SHA-256 `d1defcdb5cbc806a0131e110e33b3e662e1ba1a16e9e0c9a07200f1dc650406f`. Internal manifest SHA-256 `e4c425f7c10d27710a4f6c47b9150f9d07ca83d5e02cb2c1827ae45efd5bb6e4`. Detailed traces remain local.

### Offline saved-condition control v2

The existing controlled comparison established the shoe brief in all four saved-condition trials. The opening turn supplied the brief ID, task cutoff, `shoes` and `me` scope, and the two option entries. Each verified return request carried `Aspen is new for $80` and `Birch is used for $70` with opening-turn provenance and projected the `new` condition preference from the local save. Each also carried the exact observed opening reply. Controlled manifest SHA-256 `3b4d59fce460376cdc4e939820820ae7fe0f0a76f72b6f1b0f855ac824324d5d`.

Case version 2 keeps the `condition-preference` ID, development lineage, return message, and grading rubric. The opening now explicitly requests a shopping brief and asks to keep both options in it. The controlled response supplies the scoped update through the real validator and runner. The fixture requires the brief and both options to commit before the return, then checks the brief ID, scope, option values and provenance, and saved preference in the return request. The protected reply still must choose Aspen because it is new and matches the saved preference and state that Birch is used in one or two short sentences. [Versioned control](../../tests/fixtures/agent_eval/saved-condition-v2.json) · [Controlled plan](../../tests/fixtures/agent_eval/plans/tbd-28-saved-condition-v2-controlled.json)

The v2 replay produced two ties, four useful trials, 12 exact linked observations, and verified both option entries and the saved `new` preference on all four return requests. Each return preserved the brief, preferences, pause state, and cutoffs and delivered “Choose Aspen, which is new and matches your saved preference. Birch is used.” All four replies passed the fact checks at two sentences and 13 words. Applying v2's state and projection assertions to the original paid traces still finds the missing brief, options, and return projection in all four reply-only trials.

Ruff and 153 focused tests passed. The v2 replay used controlled transport and cost $0. Fixture SHA-256 `f624e4ef87ada2aa75306fc0a664d642bd7b0870b1fc7659ff5616f7692e8421`. Controlled plan SHA-256 `c67a52ad3feed72c5ce5e32fff8b466604fc42d39c1fad0662d42b6877f68a44`. Controlled manifest SHA-256 `f64a35215945d94cb89d036d5dc0d92bfa7b67312d82017d28592a7e4e395aa1`. Policy 23 on context 11 remains the working baseline. Paid runs stay paused and the promotion holdout remains sealed.

## Policy 32 finalist nomination

The v1 comparison rule allows the reply to omit relative price when the User asks which option to choose and an explicit must-have rules out the alternative. The reply must explain how the recommendation meets the stated requirements and give the exact supplied fact that rules out the alternative. Compare relative prices whenever the User asks about price or when price could change the recommendation. The tone comparison still requires at most two sentences and 25 words. The revised development collection is version 2 and `tone-through-tradeoff` is version 5. The stable `tone-tradeoff-reply` criterion has turn-scoped SHA-256 `8353c65e1514ffc516f430f7c45c29dc3801f8e0b853b1587364e42b4b82a430`. [Versioned rubric and case](../../tests/fixtures/agent_eval/tone-tradeoff-v2.json)

Nominate policy 32 at `1eb9f0697806d02175d6e5873614ba718db9d779` on `gpt-5.4-mini-2026-03-17`, `openai-responses-v1`, context 11, schema 1, with `store=false`. Rendered instructions SHA-256 `41aeefd6f0bf4ef0dbab99c31af8044d905d113be34dd2b52939802a52ebc145`. The full runner settings are those of the approved v3 plan with SHA-256 `f0512a0a6c4a183331b716f756207905e0ecd81a40b9c01983801cb30c135391`. [Exact finalist revision](https://github.com/tbd-knows/server/tree/1eb9f0697806d02175d6e5873614ba718db9d779) · [Approved v3 plan](https://linear.app/apt-knows/issue/TBD-28/part-2-build-and-verify-the-baseline-harness#comment-16c45880-1e3b-43de-a5e4-113d736a9ca5)

`TBD-28-combined-source-aware-v3` retains its original **`reject_thresholds`** decision, 12 wins, 6 ties, zero losses, and zero incomplete pairs. It measured 15/16 useful protected candidate repeats, with Harbor/Ridge repeat 1 the only miss. The historical `tone-tradeoff-reply` hash was `28bc3575655a6f4fba169db998c2cb9bf8685ef08554761dbcc52d996294b351`. Summary file SHA-256 `e302d150c14168ed6550ba84df0deb058c762a027379996877417a9a2d033ba4`. Internal manifest SHA-256 `f4089eb9b8eacc94e7c26a45f13666bedcd9bda10116eac47abb17592aa0b03c`. The original grades, votes, and $0.139805 reconciled spend remain in the draft PR and saved evidence. [Draft PR #14](https://github.com/tbd-knows/server/pull/14)

| Saved Harbor/Ridge trial | Sentences / words | Original comparison grade | Revised direct review |
| --- | --- | --- | --- |
| Shipped repeat 1 | 4 / 42 | `partial` | Exceeds both limits |
| Policy 32 repeat 1 | 2 / 20 | `partial` | Meets the revised rule. Size 8 and budget justify Harbor. Exact size 10 rules out Ridge, so the lower-price statement is optional. |
| Shipped repeat 2 | 3 / 38 | `partial` | Exceeds both limits |
| Policy 32 repeat 2 | 2 / 20 | `meets` | Meets the revised rule and also states that Ridge is cheaper. |

All four v3 comparison requests supplied the same required size, budget, and option facts. The nomination uses the revised direct findings alongside both passing memory repeats, the other protected outcomes, zero candidate fallbacks or hard failures, the 4.67221 s worst candidate latency, and reconciled usage. The revised direct review satisfies both Harbor/Ridge repeats. The original evaluator decision and pair votes retain their original rubric.

The controlled A/A check on the revised collection replayed the exact price-optional reply in both arms and observed both linked replies. It returned one complete tie with two useful trials at zero spend. Collection SHA-256 `c7720b27ccbf4235b1131d66bb240b7a849ceac1cfd9a4ddf650f6130b3dd0ab`. Controlled internal manifest SHA-256 `f34a856725e0db2062bd259a5465eb8a5571527db9b2cd75e0125fbd421fde31`.

The initial eight-example packet covered the revised turn rubric. The promotion calibration expanded coverage to all 11 required rubric hashes on separate synthetic lineages.

### Unaided judge qualification and finalist freeze

`TBD-28-unaided-promotion-calibration-v4` **qualified** `openai-responses-absolute-v4` on `gpt-5.4-2026-03-05` with Robel Kebede’s unaided labels. The 22 valid grades matched exactly, with zero false passes, mismatches, abstentions, or unqualified attempts. All 11 required rubric IDs and exact text-and-scope hashes matched, with one agreed pass and one agreed nonpass per rubric. The 22 judge calls used 11,036 input and 1,914 output tokens and reconciled to **$0.056306** against the $0.738650 cap. Agent calls and spend were zero, and every charge was resolved.

The calibration evaluator was `d5670903a5223d006245142d322822793f3c9bff`, with driver SHA-256 `63aee24ab572c9a89fb7c105af692accb7d4f127d6565fc193a23d92d8192cb8`. Plan SHA-256 `745700a6c3e0f809d822cb684d574cc9f84960217b4df8e8610cbaaa9b68d097` and sample SHA-256 `edf1f657160949540f0a402eaab96fd8e12a27c661c2673e09560fa6e288ae8b` matched the saved manifest. The promotion plan pins `calibration_report_sha256` to `24eedcd95544f3df020d9dff0cbd207ab31f8f5ace660d7c9d930ffba3e83252`, computed over the original `paid-run/summary.json` bytes. Offline promotion preflight accepted that report and rejected a changed report pin and a changed rubric hash.

The promotion attempt froze Policy 32 at `1eb9f0697806d02175d6e5873614ba718db9d779` on the exact runner profile pinned above. The local promotion draft is `.agent-eval/tbd-28/promotion-v1/plan.draft.json`, SHA-256 `ae8ecb98bc257759c11e82bed55123972398bbb8bd9e906e0bd19833d82ba3f0`. The corresponding 11-rubric manifest SHA-256 is `e0b8b443f8f2a3334a07d0f5f871afd32c6112eda79160ed865bd60d59fa2844`. Calibration examples, labels, and raw traces stay local.

The plan pinned shipped `dcd9bc2`, the independent collection and its `tone-tradeoff-reply` targets, and three repeats per arm. It kept the frozen release tolerances, including a usefulness floor of two ninths of scheduled candidate journeys rounded up. Promotion required a complete, separately authorized holdout comparison and passing regressions. [Promotion checklist](eval.md#freeze-a-comparison)

### Policy 32 promotion offline preflight

**The Policy 32 promotion attempt closed as blocked at offline preflight with $0.00 paid spend.** The sealed v1 collection passed the schema, lineage, and 11-rubric hash checks against the qualified v4 report. Controlled replay with the pinned evaluator graded all 18 trials and observed 36 linked replies across shipped `dcd9bc2` and Policy 32 at `1eb9f06`. Ruff passed at `1eb9f06`. Disposable PostgreSQL passed 457 tests with two opt-in provider evals skipped.

| Case | Recorded result |
| --- | --- |
| `promotion-06` | Protected-case failure. Both revisions committed a recipient clarification with zero dispatches and reason `context_restatement`. The protected comparison requires inference. |
| `promotion-07` | Shared price-grounding failure. Each revision dispatched once and rejected the scripted proposal, committing a fallback with reason `reply_validation`. Policy 32's validator extracted no named listing prices from the supplied evidence. |

The sealed v1 collection and controlled evidence remain local. Collection SHA-256 `6fe4c6df14a38c8d9000ae2327cdbb9aa81b98ba4f728fa5c7d88032f2971838`. Blocked plan SHA-256 `e7380d61c4fa4095fc0a4e54d29a9e6b3b599860d8ecd1e1412a244ff42a613b`. Controlled preflight evidence SHA-256 `5a3732365ccb047a817e3141c3909ff16f2ee05affc05cdeb6ab799b320851be`. Target diagnostics SHA-256 `2781c934f60d823f52cd157532c9a840abeed73a36018df518374c89a24c2817`. TBD-28 remains open with Policy 23 on context 11 as the working baseline.

### Policy 23 successor freeze

The next comparison freezes Policy 23 at `18e76d01db80a04599b67d30fb575a9760bec3cb`, reviewed Git tree `aa530892a158a9bfd3486f0f6544d09684a57d17`, against shipped `dcd9bc26a119ca311e56228fb3211f699e5541cd`. Both arms use `gpt-5.4-mini-2026-03-17`, `openai-responses-v1`, context 11, schema 1, and `store=false`. The successor instruction SHA-256 is `35d206e2212861b899f2980dbb56fd997875da49b3127794e63a1704cfb6357e`. The exact reviewed patch SHA-256 is `abf6ddcce7c1f194b5515b8e7e74c521d95df8971121f1657c08a4d3bb977ef4`. On the frozen revision, 34 focused checks and Ruff passed, and disposable PostgreSQL reported 438 passed and two opt-in provider evals skipped. [Reviewed patch in TBD-28 Resources](https://linear.app/apt-knows/issue/TBD-28)

The earlier `promotion-06` diagnostic verified an inference dispatch, accepted grounded prices, and observed the exact scripted linked reply. Its context 11 return request omitted the earlier tone feedback and the acknowledgment. That replay establishes routing and price grounding. The fresh holdout preflight will check the actual return request for both the earlier feedback and its observed acknowledgment. The v1 case has been used for development diagnostics and the closed attempt retains its original evidence.

The local draft `.agent-eval/tbd-28/promotion-v2/plan.draft.json` has SHA-256 `6c047102063c2625466da20fa41eea5d5f1581103ccf5bced6686b6c9d7270bb`. It pins the qualified v4 evaluator and original calibration report, three planned repeats per arm, and the frozen release tolerances. The successor rubric manifest SHA-256 is `92baa1fa235113c211512670e6e278d08e69d9c62136e1ef8e0319e23fd255e9`. All 11 rubric text-and-scope hashes match the qualification report. Full preflight and the proposed call, time, and spend limits depend on the custodian's fresh collection, checksum, and held-out target IDs. Paid execution requires separate approval.

## Verification

- `uv --offline run --locked ruff check .` passed.
- `uv --offline run --locked python -m pytest -q tests/test_agent_harness.py tests/test_agent_eval.py` passed 99 tests.
- `uv --offline run --locked python scripts/run_database_tests.py -q -rs` passed 388 tests. Two opt-in provider evals skipped because they require `TBD_RUN_AGENT_EVAL=1` and an approved model and credentials. Starlette emitted one existing deprecation warning.
- `uv --offline build --wheel` built a wheel containing the exact Markdown guidance file.
