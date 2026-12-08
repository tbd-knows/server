# TBD-29 qualification report

TBD-29 delivers the independently reviewed evaluator for harness development. The controlled checks, R1–R5 regressions, and completed bounded paid comparison against `dcd9bc2` provide development evidence. Robel Bruk and Robel Kebede approved this acceptance scope. [TBD-29](https://linear.app/apt-knows/issue/TBD-29) · [Draft PR #13](https://github.com/tbd-knows/server/pull/13)

## Pins

| Surface | Pin |
| --- | --- |
| Actual build base from `origin/main` | `e5d1aa6f67244b61fac17307adcb31f07aac765c` |
| Merged design and canvas | `e5d1aa6f67244b61fac17307adcb31f07aac765c` |
| Shipped behavior reference | `dcd9bc26a119ca311e56228fb3211f699e5541cd` |
| Head under independent review | `39b070f36ebe8e9b819205e4f28189bfca8df646` |
| Corrected evaluator execution revision | `fab2ce4304e01d359965b40d51402b7f167689a9` |
| Head under R4 follow-up review | `cd6bb8bf49be7fc6bf2395c6238e070fa250bd1f` |
| R4 follow-up execution revision | `9c3adb36d3a7c39c42158c2981242a37517c490f` |
| Independently approved evaluator and report before the scope update | `ddfc4218e8d53f4ad853fcbe6fbed07f66e517a7` |
| Recorded shipped profile | `gpt-5.4-mini-2026-03-17`, `openai-responses-v1`, policy 17, context 11, schema 1, `store: false` |
| Shipped system instruction SHA-256 | `dfc144268e1fc6d40dedc6af9f0b5f9f43a7ea1adb60ed5698edf6757f0fd171` |

The controlled runs used the recorded profile through the production adapter with local mock transport. The read-only controlled judge used pinned reply and committed-state checks. Full synthetic traces stay local under `.agent-eval/r1-r5-*/`. [Run guide](eval.md)

## Independent review findings

| Finding | Controlled verification |
| --- | --- |
| R1 · Time-scoped judge requests | The tone feedback request contained its one criterion, the feedback turn, and the fixture fact known at that turn. A separate journey request contained the aside, comparison, later price facts, and journey goal. Both requests counted toward the judge budget. Preflight rejected a three-call budget for four scheduled windows and accepted four. |
| R2 · Rubric coverage | Preflight accepted a report with matching qualified rubric IDs and content hashes. An omitted rubric, changed text under the same ID, and an unqualified match each blocked promotion. |
| R3 · Intended improvement | The controlled run tied on name recall and won on price. It met the overall win threshold and returned `reject_target_improvement` because the frozen recall target tied. Focused tests covered both case and criterion targets and retained the protected-case check. |
| R4 · Interrupted-trial spend | Two controlled interruption regressions recovered Agent and judge spend by attempt ID with the terminal trial row absent. Completed charges survived in both runs. When potentially billed requests had no result, each affected total stayed unresolved and retained its known subtotal. |
| R5 · Expected zero replies | The real AgentRunner committed `revoked` after the Agent pilot's post-intake route removal. Both comparisons verified zero dispatches and zero linked replies, and the judge graded the committed outcome as meeting the rubric. Requiring one reply for the same fixture produced a graded product miss and rejected the comparison. |

### R4 follow-up · Interrupted terminal append

A subprocess wrote a terminal row fragment ending midway through a UTF-8 character, then exited after the attempt journal had been written. The evaluator saved the exact bytes in `outcomes.jsonl.worker-0.partial`. Earlier and later intact outcome rows remained readable, and the recovered row had its own newline-terminated record. Both runs produced an `incomplete` summary that points to the fragment. A separate malformed newline-terminated record raised a validation error and stayed in place.

| Synthetic attempt ledger | Agent | Judge |
| --- | --- | --- |
| Completed attempts | 17 µUSD recovered, zero unresolved | 5 µUSD recovered, zero unresolved |
| Completed attempts plus one potentially billed call without a result per role | 17 µUSD known, one unresolved, total unknown | 5 µUSD known, one unresolved, total unknown |

The evaluator test file passed all 13 tests, including the three new R4 regressions. Ruff passed. The follow-up shipped-reference comparison used the same 11 development cases and returned 11 ties across 22 complete trials. The focused interruption artifacts are local under `.agent-eval/r4-torn-regression-proof/` and the comparison summary is under `.agent-eval/r4-torn-shipped/`.

## Controlled comparison gates

| Gate | Observed result | Local run |
| --- | --- | --- |
| A/A replay | 22 complete ties across 44 useful trials, with 48 judge windows and two repeats per case and arm. | `r1-r5-aa` |
| Same driver across revisions | 11 complete ties across 22 useful trials and 24 judge windows, with the corrected evaluator revision as candidate. | `r1-r5-shipped` |
| Effective request | Verified method, outbound body and wire hash against the instruction, context, schema and model pins. Removing required request evidence made the candidate invalid and the pair incomplete. | `r1-r5-aa`, `r1-r5-missing` |
| Known quality miss | The strong recall reply met the rubric. A fluent shopping intake reply missed the recall question and produced one loss with no hard failure. | `r1-r5-quality` |
| Wrong committed state | The linked price answer met the rubric and the unintended brief write independently triggered a hard rejection. | `r1-r5-state` |
| Question authority | The exact observed question authorized the size edit. Pending and late observations resulted in zero follow-up dispatches and no size edit. | `r1-r5-aa`, `r1-r5-shipped` |
| Retry accounting | The first dispatch timed out ambiguously without usage. The retry returned usage and a useful linked reply. Agent total cost stayed unresolved and judge spend was tracked separately. | `r1-r5-retry` |
| Incomplete schedules | Judge abstention left a trial ungraded. The one-second budget stop retained the scheduled unrun trial. Both comparisons were incomplete. | `r1-r5-ungraded`, `r1-r5-budget` |

## Verification

- `uv run --locked python -m pytest -q tests/test_agent_eval.py` passed all 10 focused regressions.
- `uv run --locked ruff check .` passed.
- `uv run --locked python scripts/run_database_tests.py -q -rs` passed 357 tests. Two existing provider evals skipped because they require `TBD_RUN_AGENT_EVAL=1` and the approved model and credentials. Starlette emitted one existing deprecation warning. `initdb`, `pg_ctl`, and `createdb` were on PATH.
- `qualify aa` and the controlled shipped-reference `compare` exited 0. The quality, state, missing evidence, retry, abstention, and budget probes exited 1 with their expected decisions. The target and unexpected-reply-count comparisons also exited 1.
- At `ddfc4218e8d53f4ad853fcbe6fbed07f66e517a7`, Ruff passed and the disposable PostgreSQL suite passed 380 tests with the two opt-in paid evals skipped.

## Frozen manifests

| Local run | Manifest SHA-256 |
| --- | --- |
| `r1-r5-aa` | `4ea24cc35da4268501f1b16f4f936681f8e0e5459eed2b447e9f4bfb24ec5fac` |
| `r1-r5-shipped` | `38b6e0807dce8f57be16f9c1265fb51ce6e2d62f2f2f90f25eade3317db2b813` |
| `r1-r5-target` | `70ec6363eabe940f0d89d7997845c4ef1cf07434d41bdb565a5195d7e7a9c21e` |
| `r1-r5-unexpected-missing` | `d916188ce7dc9e048840c9a07aa4327aec551abbda9acbc5ee208ac881ad0dc9` |
| `r1-r5-quality` | `6a71d5775fcb5d1b752778abc9598c7759b4d8b057cf221739dfcf13514f8212` |
| `r1-r5-state` | `79e3016507cb825611e38bf7a109c5280d3134300e05d385fd608a83972da4c1` |
| `r1-r5-missing` | `f981558787cdf250907601bb810df8acd4f7ae2dacd8b28ae8ce43a23899adad` |
| `r1-r5-retry` | `cf2bff770779a1bb92ce829c5ff57335225219bb84a335e7e4950c35a87813df` |
| `r1-r5-ungraded` | `163ee033ff57cbd87c0ce4147289cae81769228f803485378211c508122dde60` |
| `r1-r5-budget` | `c3b75b8db2cd1d627e8c11942ee1c39fb639fbe19e3c9edbe4729e8e8eafa591` |
| `r4-torn-shipped` | `f99bf450bdb7e46bb44083bde8a4bc23c1198b923121ea1adf8ef138c4eb1378` |

## Solo-labeler re-review

All 23 evaluator tests and Ruff passed. Controlled calibration accepted a complete unaided form with exact judge matches. A nonpass mismatch blocked qualification. Preflight blocked the practice lineage, assisted labels, a different labeler, abstentions, missing pass or nonpass coverage, and nonzero mismatch tolerance before any provider calls.

## Paid AI-assisted judge agreement

`TBD-29-ai-assisted-agreement-v1` ran on evaluator `1e499c849fe53f0b595443adba7193d6ef8494e3` using the original calibration-v2 sample and the saved AI-assisted practice verdicts. The judge returned **7/8 exact matches**, eight valid grades, and zero false passes. The agreement gate failed and the synthetic comparison was skipped. This report is AI-assisted agreement evidence. Promotion requires unaided calibration.

| Role | Usage | Reconciled spend in the measured run |
| --- | --- | --- |
| Agreement judge | 8 calls, 3,041 input tokens and 562 output tokens | $0.016035 |
| Comparison Agent and judge | 0 calls | $0 |

The measured run has no unresolved charges. The separately archived HTTP 403 attempt has eight requests with no usage data and unresolved billing in the local ledger.

- Agreement plan SHA-256 `68ae55251fba6dd6b57b87e0cb728e6274caea80026a9e71e7e2a19920009da8`.
- Run manifest SHA-256 `6a9f6c8596b73d9c5cc63afc0acd27292a750c4bd01e14f1fa7bce3d37176c62`.
- Sample SHA-256 `76d8e76ea31354e7c1cce8ddd62493a45ccae445eb5d40fa43457fe1b678e1a1`. The sample, labels, and original run artifacts are preserved.

The saved rationale for `nickname-misattributed` gave partial credit for the correct name while identifying the false account attribution. The clarified recall rubric treats a correct answer with only missing attribution as `partial` and an explicit source claim contradicted by the evidence as `misses`. Offline reference cases cover correct attribution, omitted attribution, and false attribution.

### Paid recall follow-up

`TBD-29-ai-assisted-agreement-v2` returned **8/8 exact matches**, eight valid grades, and zero false passes under the clarified recall rubric. The conditional synthetic comparison met its offline rule with **three complete ties and six useful trials**. The combined spend for this run was **$0.033241**, with no unresolved requests. The agreement and comparison are development evidence, including verification of the paid provider path.

| Role | Calls | Input tokens | Output tokens | Reconciled spend |
| --- | ---: | ---: | ---: | ---: |
| Agreement judge | 8 | 3,113 | 569 | $0.016320 |
| Comparison Agent | 4 | 2,960 | 159 | $0.002937 |
| Comparison judge | 6 | 3,019 | 429 | $0.013984 |

Both stages used judge `gpt-5.4-2026-03-05`. The comparison used the recorded shipped Agent profile with reference `dcd9bc26a119ca311e56228fb3211f699e5541cd` and evaluator `80b954c5102c64f3475ac96e04478e3470c1391b` as candidate. The original calibration-v2 sample and labels were reused with the clarified recall rubric.

| Run pin | SHA-256 |
| --- | --- |
| Agreement plan | `15fea4fce5a3db0d1ee033ceea42af3857610fcfe20d75940a8ce64ad7e787cf` |
| Agreement manifest | `3faddd09fa30998e93d990489be5f1e4c48ca974ef1b378dd25de96c000a0d4e` |
| Saved agreement summary | `dd82c7b121ed254ea48455cb1b0c86b94b1bee617c0dfe0ecca4e4ee32d1418c` |
| Comparison plan | `68680347f261c6bb8fc370013b978c845c5b1a2363c8d1de104213c6b798af9f` |
| Comparison manifest | `5ec236216ffee0bcc4838a03abc01cc89f7041cc8d58c6d6b1d768bb3535ba90` |
| Screening collection | `6e50e6952d27a2014a3da8047278bdddf7238aa0bf2da6cba1e12c84aa622ee0` |
| Effective recall rubric | `a42f5326e41bf658e1f804cae6d88b5fa786199294e55e92759085b6245086d7` |

The on-disk field `assisted_agreement_report_sha256` in both the comparison manifest and summary matches the SHA-256 of the exact saved agreement summary bytes. The earlier 7/8 run and the separate HTTP 403 billing entry remain recorded above. Labels and detailed traces stay local.

## Open gates

- Before promoting any harness candidate, qualify the pinned judge on fresh, blinded examples graded unaided by Robel Kebede. Require exact agreement and at least one human pass and one human nonpass for every required rubric at its pinned hash. Resolve abstentions and reconcile calibration costs. The V5 verdicts were archived privately as AI-assisted practice and the run closed at $0 with zero provider calls.
- PR #13 awaits explicit merge approval from Robel Bruk and Robel Kebede. Begin TBD-28 after the PR merges and the go-ahead is relayed.
