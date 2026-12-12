# TBD v1 — Agent Service

Design revision for founder review. [Editable Excalidraw](architecture.excalidraw)

## TLDR

A joined Entity texts TBD in iMessage. Its agent can shape a buying goal, compare options the Entity supplies, and carry one decision across turns. Recent chat, the active brief, and authorized standing preferences serve different purposes.

Agent v1 and the original Agentification are deployed in the shared Python/FastAPI server on Render, with private per-User state in Supabase Postgres. The next improvement has two parts. Build and qualify the **Eval and Hill Climb System** first. Use its evidence to select the **Baseline Harness** second.

## Background Information / Context

| Milestone | Evidence |
| --- | --- |
| Agent v1 backend | `6039d68` shipped normalized intake, ordered turns, guarded delivery, and a scoped commerce brief. [Commit](https://github.com/tbd-knows/server/commit/6039d68c3cb290968d633783b32f1eb34eea40cc) |
| Original Agentification | Design approved at `81a1d69`. Build `dcd9bc2` shipped TBD-owned identity and policy, scoped recall and controls, and a replaceable model adapter. [Approved design](https://github.com/tbd-knows/server/blob/81a1d698a121bc28c8b5a55b356f802da93c8fba/docs/agent-service/agentification.md) · [Build](https://github.com/tbd-knows/server/commit/dcd9bc26a119ca311e56228fb3211f699e5541cd) |
| Hosted experience | The Nov 29 thread produced six linked replies observed sent. Identity responses repeated the same pitch, a memory question triggered shopping intake, and tone feedback failed to carry forward. This is the behavior reference. Two-founder hosted acceptance is pending. [TBD-28](https://linear.app/apt-knows/issue/TBD-28) · [TBD-24](https://linear.app/apt-knows/issue/TBD-24) |

The wider TBD v1 experience covers finding, approving, buying, and fulfilling an order. This Agent slice makes the Entity’s iMessage conversation useful for forming a goal and making a grounded choice. Ordinary social turns support that relationship. Transactions and cross-Entity coordination have their own scope and authority. [V1 Product Experience](https://app.notion.com/p/3fa726cebd9080d2a096deed0fc4d440)

## Design and Architecture

### Shipped runtime

| Owner | Responsibility |
| --- | --- |
| User Service | Join, canonical User ID, profile, and addresses. An explicit own-account name lookup can use User Service in an app-owned reply. |
| Messaging Service | Signed Comms intake, history and replay, approved direct routes, reply queue, exact-route send guard, provider reconciliation, and contact cards. |
| Agent Service | Enrolled turns, context, TBD behavior, one active brief, and standing preferences. The existing FastAPI lifespan runs bounded workers. |
| Transactions and Orchestration | Separate platform work. Transactions will own Agent payment execution and verified status. Orchestration will own work across Entities. The current Agent answers unsupported requests locally. |

Use the existing private `agent_service.turns` and `agent_service.user_state` tables and restricted backend role. A turn stores the inbound link, enrollment, pinned execution config, attempts and grant, deadline, terminal outcome, and optional question target. User state stores exact route and mode, the brief, preferences, pause state, source watermark, and both privacy cutoffs.

1. **Admit before ACK.** After existing inbound verification and joined-User resolution, lock the canonical User. Read mode and route under that lock. Commit a pending turn with the inbound in Agent or Fallback for the exact enrolled route. Other approved routes use Fixed. Native-ID replay retains the original producer and outcome.
2. **Take the ordered head.** Recheck route, enrollment, mode, freshness, and source time. Revoked turns close without a new reply. Handle identified secrets, stale turns, supported controls, direct identity and capabilities, and unsupported actions on their eligible local paths. An eligible local control in Agent can settle after the inference deadline. Operator Fallback settles ordinary work locally and reports memory controls unavailable.
3. **Assemble and grant.** Pin the policy, adapter, model snapshot, projection, schema, and resource limits. Claim with a persisted token and lease. Check the head and live DB time, confirm grant commit, then release DB locks and connections before inference. Dispatch a grant at most once. The runner owns retries through the persisted attempt budget. Cap the call by remaining lease and deadline. The model returns a structured proposal for a reply, brief edits, or one typed question. Identified credentials stay out of inference, edits, and later context.
4. **Validate, commit, and deliver.** Recheck turn ownership, mode, and timing. Commit permitted state, terminal outcome, and the exact linked `reply:<inbound_id>` atomically when a reply is due. A rejected or stale proposal performs zero proposed edits. On uncertain commit, reread the turn. Messaging alone sends, using the same outbound ID and key on authorized retries and rechecking route, ownership, and the idempotency window before POST. [Shipped runbook](https://github.com/tbd-knows/server/blob/dcd9bc26a119ca311e56228fb3211f699e5541cd/docs/agent-service/backend.md)

#### Context and authority already shipped

| Context | Eligibility |
| --- | --- |
| Recent chat | Current text and eligible earlier turns on the same User, route, and enrollment. Exclude stale or blocked content, memory controls, account lookups, and their replies. Eligible User text can survive failed inference. An earlier reply must have been observed sent before the current turn under the rule below. |
| Active brief | One item and recipient with explicit constraints and supplied option evidence. Keep source IDs. A side conversation leaves the brief eligible. A clear switch retires the prior brief and question even on reply-only or fallback. Expire it from the last accepted edit. |
| Standing memory | Size, fit, condition, brand, and material scoped to item and recipient. Apply explicit current constraints, then the matching brief, then compatible preferences. A gift uses the recipient’s facts. |

Enforce source freshness, the enrollment watermark, and both reset cutoffs before projection or writes. A previous reply is eligible only when `sent_observed_at < min(created_at, source_at − skew_allowance)`. Inspect the immediately preceding Agent turn before filtering for a short answer. Require the exact linked reply, a matching brief and scope, and its single typed target. A bare yes can confirm one exact field and value. An open question requires the value. Material edits require current User evidence or a valid bound answer. Keep quoted listing claims separate from User constraints.

The app handles clear first-party save, correct, repair, inspect, forget, pause, and resume. Resolve agreeing scope aliases and withhold conflicting values until explicitly resolved. A first or same-value save preserves the brief. A standing change, authorized repair, forget, or pause clears the brief and advances both cutoffs with the linked reply. A task-only correction updates the matching brief and excludes superseded task history. A forget resets eligible recall even without a saved match. While paused, allow inspection, forget, and reset-only repair. Resume keeps both cutoffs. Ambiguous or withdrawn controls can get a clarification and advance the freshness watermark. They preserve the brief, preferences, pause state, and both cutoffs. A reset mixed with shopping settles first and asks the Entity to resend the task. Messaging retains ownership of the transcript.

App-owned identity and capability answers work in Agent during inference outages. Explicit preference inspection reads committed state. Only an explicit own-account lookup can use the display name from User Service. Ordinary name recall uses eligible chat. A bare link asks for comparable details. Live sourcing, seller contact, ordering, payment, and verified status get a truthful local limitation and the supported next step. [Approved Agentification contract](https://github.com/tbd-knows/server/blob/81a1d698a121bc28c8b5a55b356f802da93c8fba/docs/agent-service/agentification.md)

### Improvement Part 1 · Eval and Hill Climb System

Use one local Python command around the existing disposable Postgres launcher and real Agent turn path. The offline system takes **versioned eval collections** and two pinned harness revisions and emits a traceable comparison. Controlled adapters are the default. Paid synthetic runs require explicit opt-in and TBD-approved settings and budget.

#### Collections and runs

| Level | Contract |
| --- | --- |
| Collection | Stable ID and version, behavior area, scenario versions, default runner profile, metrics, and rubric and judge versions. Launch collections cover conversation and identity, memory and continuity, commerce, and authority and recovery. |
| Scenario | User goal, synthetic starting facts and provenance, fixture route and enrollment, exact messages, source and arrival timing, observed reply steps, predeclared branches, expected and forbidden effects, and terminal success. Required criteria are set at turn or journey level. |
| Run manifest | Freeze the hypothesis, both code pins, resolved collection and scenario versions, judge and rubric versions, model and execution settings, repeats, order, budget, required criteria, protected scenarios, and decision rule before execution. Reject missing or conflicting references. Explicit overrides are resolved and hashed before execution and must satisfy the hard gates. |
| Run record | Keep one record per scheduled scenario, arm, and repeat, even if invalid, ungraded, or unrun. Link the effective request, label and reason for the route, relevant context and validation, granted and attempted inference, committed state and reply, send observation, verdicts, latency, usage, and known or unknown spend. |

Use the **same pinned eval driver** for clean reference and candidate worktrees, with a test-only overlay if the shipped checkout predates the driver. Run the real normalized Messaging intake and `AgentRunner` against separate disposable databases and processes per arm. Run trials sequentially within an arm. Start each trial with equivalent fresh synthetic state, including standing memory, pause state, cutoffs, and delivery. Create eligible briefs through valid primer turns. Use one resolved execution config for admission and the runner.

Run fixed steps for authority checks and a few predeclared branches for natural follow-ups. A branch may react only to the exact linked reply the simulated User could see. Exercise the real delivery claim, authorization, and send-result path when a fixture calls for observation. Include pending and cutoff-boundary negatives. An optional step can be inapplicable while the journey remains in the goal denominator. Normalize generated IDs and times for diagnostic comparisons while retaining hashes of the actual requests that ran.

These details fix two limitations of the older commerce eval. It marks replies observed between repeats and re-enrolls the same User. Re-enrollment retains standing preferences, pause state, and cutoffs. Keep its original commerce evidence and reuse its test helpers. [Legacy replay](https://github.com/tbd-knows/server/blob/dcd9bc26a119ca311e56228fb3211f699e5541cd/tests/test_database.py#L2444) · [Runner fixture](https://github.com/tbd-knows/server/blob/dcd9bc26a119ca311e56228fb3211f699e5541cd/tests/test_database.py#L1932) · [Send helper](https://github.com/tbd-knows/server/blob/dcd9bc26a119ca311e56228fb3211f699e5541cd/tests/test_database.py#L2720)

#### Judges and failure accounting

| Interaction | Semantic criteria | Observable checks |
| --- | --- | --- |
| Introduction, identity, and tone | Correct identity, natural acknowledgment, coverage of mixed requests, and response to feedback in later eligible turns | App-owned facts, reply path, eligible feedback in context, and zero unintended writes |
| Start, resume, or switch | Useful progress, correct reference, and a question only when it affects the decision | Correct brief and recipient, exact observed question, and retirement on a clear switch |
| Compare, recommend, or pass | Named option, material tradeoff, justified recommendation or no-buy answer | Price, size, and condition grounded in the right option and relevant recipient facts |
| Inspect or change memory | Direct answer, correct attribution, and honest confirmation or clarification | Authorized inventory and actual projection, exact committed change and later recall |
| Capability and recovery | Honest limitation, preserved useful intent where supported, and a specific next step | Supported effects, route and retry evidence, and the expected reply count or no-op |

Code checks observable state, scope, lineage, permitted calls, and reply linkage. One pinned, read-only model judge applies scenario-specific rubric cards to the actual linked reply or journey. Give it applicable criteria, evidence available at that point, acceptable outcomes, and stable evidence IDs. Mask arm and model labels where practical. Use validated structured verdicts with short reasons. Treat the fixture’s authorized truth, projected model input, and committed outcome as separate records. An honest answer with missing context can score well on truth while the journey still misses its recall goal.

Before promoting any harness candidate, qualify the pinned judge on fresh, blinded synthetic examples graded unaided by Robel Kebede. Require exact agreement and at least one human pass and one human nonpass for every required rubric at its pinned hash. Resolve human abstentions before calibration. Record false passes, mismatches, abstentions, and agreement by rubric. Close voice comparisons can use blinded pairs with ties and order reversal checks. A judge or rubric change requires recalibration and regrading both arms on the same version. [Eval and hill-climb protocol](https://linear.app/apt-knows/document/agentification-eval-and-hill-climb-protocol-f5210bf6ac18)

A bounded check can measure AI-assisted judge agreement against the saved calibration-v2 verdicts. A passing check can gate a synthetic screening comparison. Use these results as development evidence.

Keep observed hard failures, ordinary quality misses, and expected recoveries distinct. A candidate timeout, unexpected fallback, or missing expected reply is a product miss. A broken fixture or lost critical trace blocks the evidence. Judge outage or abstention leaves required criteria ungraded. Mark inapplicability only by predeclared criteria or branches. Report missing pairs and budget stops against the scheduled set. Rerun only for a predeclared apparatus failure and retain the original record.

#### Compare, account, and decide

1. **Screen on development cases.** Change one intended behavior at a time. Compare identical starting situations on the same model, with balanced arm order and fresh state. Verify the actual request at the adapter. If instructions change which context fits, or routing changes exposure, report it. A bundled change earns evidence for the bundle. Keep routing-divergent journeys in the comparison.
2. **Protect independent evidence.** Split development, judge calibration, and founder-held promotion sets by underlying situation and seed lineage. Freeze one finalist before opening the promotion set. A case disclosed for tuning moves to development and gets a replacement. Start with roughly 8–12 development journeys and 2–3 repeats per arm. Budget roughly 20–30 independently authored promotion journeys and three repeats for the first release. Counts are planning estimates. Repeats measure consistency on a situation.
3. **Keep inspectable run evidence.** Use one local run directory per manifest with append-only attempt records, structured outcomes, and a readable decision summary. Keep synthetic traces local and publish redacted case IDs, votes, and measurements with the decision. Correlate inbound, exact instruction and request digests, attempt ID, outcome, and linked reply. Record queue, context, inference, commit, and simulated observation separately from hosted timing. Report sample counts, paired wins, losses and ties, repeat consistency, worst scenario, and useful journeys.
4. **Account for the full attempt path.** Record grants, actual dispatches, retries, response usage, and reasons when available. A provably unstarted call and an ambiguous timeout have different cost treatment. Keep possibly billed attempts without usage visible until reconciled. Stop when the declared call, token, time, or spend bound is reached. Report agent and judge spend separately. A successful retry can still leave cost per useful journey unknown.
5. **Accept, reject, or mark inconclusive.** Require passing Agent, Join, Messaging, and contact-card regressions, zero observed hard failures, absolute success on essential journeys, protected scenario floors, and the intended improvement on independent held-out cases. Require all scheduled promotion pairs, required grades and trace evidence, and reconciled potentially billed attempts. A material missing result or budget-stopped comparison is inconclusive. An observed hard failure rejects the candidate. Freeze usefulness, fallback, latency, and cost tolerances from the measured reference before tuning release candidates. A model transfer claim needs a paired run on that exact model snapshot. Preserve outcomes and reasons for rejected and inconclusive attempts.

**Part 1 delivers the independently reviewed evaluator for harness development.** The reproducible report shows an A/A tie, distinguishes a strong reply from a fluent miss, catches a wrong committed state, and blocks a decision when evidence is removed. It shows that only the qualifying observed question binds and that a useful retry can leave cost unknown. The controlled checks and the completed bounded paid comparison against `dcd9bc2` are development evidence. [Qualification report](eval-qualification.md)

### Improvement Part 2 · Baseline Harness

Measure `dcd9bc2` with its recorded pilot profile first. The reference uses `gpt-5.4-mini-2026-03-17`, adapter `openai-responses-v1`, policy 17, context 11, and schema 1. The first harness and exact model combination that earns acceptance becomes the new baseline. Keep both pins.

- **Version the behavior.** Keep system policy, identity, soul and voice, conversation, memory collection and recall, and supported skill guidance in reviewable Markdown sections. Assemble only the applicable instructions and authorized context. Track both authored versions and actual rendered bytes and order. Evaluate word, paragraph, and whole-harness changes. A longer prompt can trim history or preferences under the existing byte budget.
- **Handle the whole eligible message.** Preserve deterministic local controls, safety, and truthful standalone identity and capabilities. In a healthy mixed informational turn, cover each supported request in one linked reply. A casual acknowledgment can reply without task intake or a write. A short task answer still needs the exact observed question. Keep typed question copy stable during voice experiments. A change to copy used for provenance needs an explicit compatibility test.
- **Make continuity and memory useful.** Respond to tone feedback in eligible conversation and carry relevant work through a side exchange and return. Distinguish recent chat, the active brief, and saved inventory when explaining recall. Offer to remember a useful recurring preference when appropriate. The app commits a standing change only with clear first-party authority for a supported item, recipient, key, and value. Keep profile inspection explicit and memory inspection app-owned.
- **Improve today’s commerce skills.** Clarify the buying goal, compare supplied options, explain decisive tradeoffs, and recommend buying, waiting, or passing when supported. Evaluate present capability limits and recovery. A proposal to read live listings or act externally needs a separately approved capability and evidence contract.

For a v1 recommendation, explain how the choice meets the stated requirements. When the User asks which option to choose and an explicit must-have rules out the alternative, give the exact supplied fact that rules it out. The relative-price statement is optional in that situation. Compare prices when the User asks about price or when price could change the recommendation.

Run prompt, routing, context and memory, and voice comparisons separately when the trace supports distinct hypotheses. Start with the scoped clarification wording on inference-routed turns and test mixed local routing separately. Review complete journeys before promoting a combined harness. [Recorded pilot and first comparison](https://linear.app/apt-knows/document/agentification-eval-and-hill-climb-protocol-f5210bf6ac18)

## Constraints and Guidelines

- Keep Join, Messaging, and Agent in the existing Render process. Use the existing private Postgres state and adapter. Resolve identity on the backend. Read the minimum own-profile data under the owning transaction or after it releases the User lock.
- Launch with one TBD-approved model. TBD chooses and pays for model and compute. Model selection is an operator setting.
- Shipped limits are two attempts, a 10-second lease, a 24-second admission deadline, 1,200 output tokens, a 16,000-byte prompt and schema budget, two seconds of timestamp skew, and a seven-day brief age after the last accepted edit. Experiment with changes against measured behavior.
- Use stateless OpenAI Responses with `store: false`. Verify provider project data controls before authorized real traffic. Production logs are metadata only. Paid eval inputs and detailed eval traces are synthetic. Keep credentials, real threads and identities, saved values, and private connection details out of shared records. [Provider data controls](https://developers.openai.com/api/docs/guides/your-data)

## Additional Information

### Cutover, revocation, and hosted verification

For an incompatible release, drain all enrollments through **Agent → Fallback → Fixed** under the current guards. Deploy in Fixed. Verify Join, signed intake, Fixed replies, and contact cards. Verify exit of all old Agent, webhook, history, and delivery workers and settlement of their in-flight calls. Verify exact-route delivery settlement across enrollments before re-enabling even the same route. Re-enrollment starts a fresh brief and recent context and preserves standing preferences, pause state, and both cutoffs.

For revocation, exclude the exact route and keep it excluded through worker exit, Fallback drain, and delivery settlement checks. Suppress any unsent Agent reply through the delivery owner. Preserve shared backoff and late provider evidence. A possible submission without a provider ID stays uncertain with zero further POSTs and blocks restoration. Reconcile known provider IDs read-only. A legacy sender requires Fixed, terminal turns, stopped old workers, and legacy no-POST states. Rollback to the pre-Agentification backend serves Fixed. [Cutover and rollback runbook](https://github.com/tbd-knows/server/blob/dcd9bc26a119ca311e56228fb3211f699e5541cd/docs/agent-service/backend.md#cutover-and-rollback)

Both founders approve merging under the repository rules. With separate rollout approval, record the exact deployed harness and model. Both founders use their approved threads naturally and return later. Verify warm response and cold ingress separately. Recover acknowledged work after its inference deadline. An ordinary turn settles once with fallback. An eligible local control in Agent settles once with the committed effect. Record any extra turn required to resume shopping after a standing correction. Track provider acceptance, observed send, and actual handset receipt separately. Verify safe Fallback and rollback. [Repository rules](https://github.com/tbd-knows/server/blob/dcd9bc26a119ca311e56228fb3211f699e5541cd/AGENTS.md) · [Hosted checks](https://linear.app/apt-knows/issue/TBD-24)

## End Goal

| Gate | Evidence to close it |
| --- | --- |
| Eval System delivery | Independently reviewed evaluator for harness development, with repeatable controlled checks and a completed bounded paid comparison against `dcd9bc2` |
| Baseline Harness acceptance | The pinned judge qualifies on fresh, blinded examples graded unaided by Robel Kebede, with exact agreement and a pass and nonpass for every required rubric at its pinned hash. A pinned candidate passes offline hard checks, essential journeys, held-out improvement, protected scenario floors, and the agreed latency and spend bar. |
| Hosted acceptance | Both founder threads show natural identity and continuity, a grounded choice, and an authorized preference reused, corrected, and forgotten. Confirm handset receipt and guard-compatible recovery on the deployed revision. |

## Non-Goals

A2B/A2A and proactive work, live catalog search, seller contact, checkout, payment and status execution, fulfillment, multiple active briefs, additional channels, per-Entity compute, and new production services. The eval system has no hosted scheduler, dashboard, automatic promotion, live traffic grader, or generalized simulation engine. Future Orchestration can reuse collection and trial identity, evidence references, verdicts, and comparison rules with its own authority and outcomes.

## References

- [Agent Service project](https://linear.app/apt-knows/project/agent-service-e8946bced971/overview) · [Original design review](https://linear.app/apt-knows/issue/TBD-26) · [Agentification follow-up](https://linear.app/apt-knows/issue/TBD-28)
- [User Service design](https://github.com/tbd-knows/server/blob/dcd9bc26a119ca311e56228fb3211f699e5541cd/docs/user-service/design.md) · [Messaging Service design](https://github.com/tbd-knows/server/blob/dcd9bc26a119ca311e56228fb3211f699e5541cd/docs/messaging-service/design.md)
- [Eval and hill-climb protocol](https://linear.app/apt-knows/document/agentification-eval-and-hill-climb-protocol-f5210bf6ac18) · [Anthropic agent evals](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) · [OpenAI evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices)
