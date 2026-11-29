"""Controlled regressions for independent review of the offline Agent evaluator."""

from contextlib import nullcontext
import json
from pathlib import Path
import subprocess
import sys
from time import monotonic
from types import SimpleNamespace

import pytest

with pytest.MonkeyPatch.context() as imports:
    imports.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    import agent_eval as driver
    from agent_eval_calibration import Sample, rubric_coverage
    from agent_eval_runtime import JUDGE_VERSION, Calls, empty_row, grade_case, inspect_step
    from agent_eval_spec import ImprovementTarget, append_json, required_rubrics, sha, summarize


@pytest.fixture
def collection():
    return driver.load_collection(driver.DEV)


@pytest.fixture
def cases(collection):
    return {case.id: case for case in collection.cases}


def plan():
    return driver.qualification(SimpleNamespace(probe="aa"))


def record(step, reply, *, outcome="model", dispatches=1, committed=None):
    return {
        "id": step.id, "message": step.message, "reply_text": reply,
        "replies": [{"text": reply}] if reply else [], "outcome": outcome,
        "dispatch_count": dispatches, "context_for_judge": [], "committed_for_judge": committed or {},
    }


def test_judge_windows_exclude_future_messages_criteria_facts_and_journey_goal(cases, collection):
    case = cases["tone-return"]
    events = []
    calls = Calls(plan(), monotonic() + 10, events.append, {"agent": 0, "judge": 2})
    records = [record(step, step.controlled["reply"]) for step in case.steps]

    grades = grade_case(case, records, calls, fault="none")
    requested = [event for event in events if event["event"] == "call_entered"]
    assert {grade["criterion_id"]: grade["verdict"] for grade in grades} == {
        "acknowledgment": "meets", "continuity": "meets",
    }
    assert len(requested) == len({entry["attempt_id"] for entry in requested}) == 2
    early, journey = [json.loads(entry["request"]["context"]) for entry in requested]
    assert early == {
        "case_id": "tone-return", "scope": "feedback",
        "truth": case.steps[0].truth,
        "cards": [{"criterion_id": "acknowledgment", "rubric": case.criteria[0].rubric}],
        "evidence": [{
            "id": "feedback", "message": records[0]["message"], "reply": records[0]["reply_text"],
            "reply_count": 1, "outcome": "model", "dispatch_count": 1, "projected": [], "committed": {},
        }],
    }
    assert [entry["id"] for entry in journey["evidence"]] == ["feedback", "aside", "compare"]
    assert journey["goal"] == case.goal and journey["truth"] == case.steps[0].truth + case.steps[2].truth
    assert len(journey["cards"]) == 1 and journey["cards"][0]["criterion_id"] == "continuity"
    assert driver.judge_calls_per_arm(collection) == len(collection.cases) + 1


@pytest.fixture
def promotion(cases, collection, tmp_path, monkeypatch):
    holdout = [
        cases[key].model_copy(update={"lineage": f"holdout/{key}"}) for key in ("recall-intro", "grounded-choice")
    ]
    candidate = plan().candidate
    sealed = collection.model_copy(update={"cases": holdout, "split": "promotion", "finalist": candidate.revision})
    path = tmp_path / "calibration.json"
    args = SimpleNamespace(authorize_paid="controlled-preflight", calibration_report=path)
    monkeypatch.setenv("TBD_EVAL_OPENAI_API_KEY", "controlled-preflight-only")
    budget = {"calls": 4, "input_tokens_per_call": 5000, "input_microusd_per_million": 10,
              "output_microusd_per_million": 10, "cap_microusd": 100}
    frozen = plan().model_dump()
    frozen.update(purpose="promotion", repeats=1, judge_model="test-judge-2026-01-01",
                  targets=[{"case": "recall-intro", "criterion": "recall"}],
                  paid={"approval": args.authorize_paid, "agent": budget, "judge": budget})
    frozen["rule"].update(minimum_wins=1, minimum_useful=2)
    return sealed, args, frozen


def test_promotion_preflight_requires_matching_qualified_rubrics(promotion):
    sealed, args, plan_data = promotion
    sample = Sample.model_validate_json(driver.CALIBRATION.read_bytes())
    selected = [example for example in sample.examples if example.criterion in ("recall", "choice")]
    evidence = [
        {"flags": {"agreed": 1, "exact": 1}, "founder_consensus": verdict}
        for verdict in ("meets", "misses", "meets", "partial")
    ]
    coverage = rubric_coverage(selected, evidence, maximum_misses=0)
    assert {key: entry["sha256"] for key, entry in coverage.items()} == required_rubrics(sealed.cases)
    report = {
        "qualified": True, "judge_model": plan_data["judge_model"], "judge": JUDGE_VERSION,
        "rubrics": driver.RUBRIC_VERSION, "driver": driver.driver_pin(),
        "lineages": [example.lineage for example in selected], "rubric_coverage": coverage,
    }

    def save():
        args.calibration_report.write_text(json.dumps(report))
        plan_data["calibration_report_sha256"] = sha(args.calibration_report.read_bytes())
        return driver.Plan.model_validate(plan_data)

    driver.validate(save(), sealed, args)
    missing = coverage.pop("choice")
    with pytest.raises(ValueError, match="promotion rubric choice lacks matching qualification"):
        driver.validate(save(), sealed, args)
    coverage["choice"] = missing
    choice = sealed.cases[1]
    changed = choice.criteria[0].model_copy(update={"rubric": choice.criteria[0].rubric + " Use exactly ten words."})
    edited = sealed.model_copy(update={"cases": [sealed.cases[0], choice.model_copy(update={"criteria": [changed]})]})
    with pytest.raises(ValueError, match="promotion rubric choice lacks matching qualification"):
        driver.validate(save(), edited, args)
    coverage["choice"]["qualified"] = False
    with pytest.raises(ValueError, match="promotion rubric choice lacks matching qualification"):
        driver.validate(save(), sealed, args)


def test_paid_preflight_reserves_all_windows_including_feedback_and_journey(cases, collection, promotion):
    _, args, plan_data = promotion
    screening = collection.model_copy(update={"cases": [cases["tone-return"]]})
    plan_data.update(purpose="screening", targets=[])
    plan_data["paid"]["judge"] = {**plan_data["paid"]["judge"], "calls": 3}
    with pytest.raises(ValueError, match="judge call budget does not cover"):
        driver.validate(driver.Plan.model_validate(plan_data), screening, args)
    plan_data["paid"]["judge"]["calls"] = 4
    driver.validate(driver.Plan.model_validate(plan_data), screening, args)


def test_promotion_requires_frozen_nonoverlapping_targets(promotion):
    sealed, args, data = promotion
    for targets, reason in (
        ([], "requires frozen improvement targets"),
        ([{"case": "recall-intro", "criterion": "unknown"}], "outside the frozen schedule"),
        ([{"case": "recall-intro"}, {"case": "recall-intro", "criterion": "recall"}], "overlapping"),
    ):
        with pytest.raises(ValueError, match=reason):
            driver.validate(driver.Plan.model_validate({**data, "targets": targets}), sealed, args)


@pytest.mark.parametrize("criterion", [None, "recall"], ids=["case-target", "criterion-target"])
def test_unrelated_price_win_does_not_promote_a_name_recall_tie(promotion, criterion):
    sealed, _, data = promotion
    frozen = driver.Plan.model_validate({
        **data, "targets": [ImprovementTarget(case="recall-intro", criterion=criterion)],
    })
    rows = []
    for case in sealed.cases:
        for arm in ("reference", "candidate"):
            row = empty_row({"arm": arm, "case": case.id, "repeat": 1}, "graded")
            useful = case.id == "recall-intro" or arm == "candidate"
            row.update(
                useful=useful, agent_microusd=0, judge_microusd=0, trial_ms=1,
                grades=[{"criterion_id": case.criteria[0].id, "verdict": "meets" if useful else "misses"}],
            )
            rows.append(row)
    rejected = summarize(frozen, sealed.cases, rows)
    assert rejected["totals"] == {"win": 1, "loss": 0, "tie": 1, "incomplete": 0}
    assert rejected["target_totals"] == {"win": 0, "loss": 0, "tie": 1, "incomplete": 0}
    assert rejected["decision"] == "reject_target_improvement"

    rows[0].update(useful=False, grades=[{"criterion_id": "recall", "verdict": "misses"}])
    accepted = summarize(frozen, sealed.cases, rows)
    assert accepted["target_totals"]["win"] == 1 and accepted["decision"] == "meets_offline_rule"

    rows[-1]["useful"] = False  # The unrelated grounded-choice case is protected.
    assert summarize(frozen, sealed.cases, rows)["decision"] == "reject_thresholds"


def log_interrupted_trial(journal, trial, ambiguous):
    append_json(journal, {"event": "trial_started", "trial": trial})
    for role, cost in (("agent", 17), ("judge", 5)):
        finished = {"trial": trial, "role": role, "attempt_id": f"{role}-1", "request_sha256": "unchanged-request"}
        for event in ("call_entered", "http_request", "call_result"):
            append_json(journal, {**finished, "event": event, "possibly_billed": event != "call_entered",
                                  "microusd": cost if event == "call_result" else None})
        if ambiguous:
            pending = {**finished, "attempt_id": f"{role}-2", "microusd": None}
            append_json(journal, {**pending, "event": "call_entered", "possibly_billed": False})
            append_json(journal, {**pending, "event": "http_request", "possibly_billed": True})
        if role == "agent":
            append_json(journal, {**finished, "attempt_id": "agent-unstarted", "event": "call_entered"})


@pytest.mark.parametrize("ambiguous", [False, True], ids=["completed-charges", "inflight-dispatches"])
def test_interrupted_trial_recovers_agent_and_judge_spend_by_attempt_id(tmp_path, ambiguous):
    trial = "1:candidate:recall-intro"
    scheduled = [{"trial": trial, "case": "recall-intro", "arm": "candidate", "repeat": 1}]
    journal = tmp_path / "attempts.jsonl"
    log_interrupted_trial(journal, trial, ambiguous)
    assert not (tmp_path / "outcomes.jsonl").exists()
    row, = driver.recover_outcomes(scheduled, tmp_path, driver.read_jsonl(journal))
    assert row["status"] == "invalid" and row["missing"] == ["missing_terminal_worker_record"]
    for role, charge in (("agent", 17), ("judge", 5)):
        assert row[f"{role}_calls"] == 1 + ambiguous + (role == "agent")
        assert row[f"{role}_known_microusd"] == charge
        assert row[f"{role}_unresolved_calls"] == int(ambiguous)
        assert row[f"{role}_microusd"] == (None if ambiguous else charge)


@pytest.mark.parametrize("ambiguous", [False, True], ids=["completed-charges", "inflight-dispatches"])
def test_torn_terminal_append_preserves_fragment_and_writes_incomplete_summary(tmp_path, monkeypatch, cases, ambiguous):
    frozen = plan().model_copy(update={"cases": ["grounded-choice", "recall-intro"], "repeats": 1})
    output = tmp_path / "run"
    outcomes = output / "outcomes.jsonl"
    args = SimpleNamespace(collection=None, output=output)
    interrupted = "1:reference:recall-intro"
    # Exit the writer mid-character after a prior terminal record and an intact attempt ledger.
    fragment = ('{"trial":"' + interrupted + '","grades":[{"reason":"').encode() + b"\xe2\x80"
    intact = []

    def child(_path, command, _env, _log, _timeout):
        for job in driver.read_json(Path(command[-1]))["jobs"]:
            if job["trial"] == interrupted:
                log_interrupted_trial(output / "attempts.jsonl", interrupted, ambiguous)
                return subprocess.run([
                    sys.executable, "-c", "import os, sys; fd = os.open(sys.argv[1], os.O_WRONLY | os.O_APPEND); "
                    "os.write(fd, bytes.fromhex(sys.argv[2])); os._exit(137)", str(outcomes), fragment.hex(),
                ], check=False).returncode
            criterion, = cases[job["case"]].criteria
            row = empty_row(job, "graded")
            row.update(useful=True, agent_microusd=0, judge_microusd=0, trial_ms=1,
                       grades=[{"criterion_id": criterion.id, "verdict": "meets"}])
            append_json(outcomes, row)
            intact.append(row)
        return 0

    monkeypatch.setattr(driver, "checkouts", lambda _: nullcontext({frozen.reference.revision: tmp_path}))
    monkeypatch.setattr(driver, "disposable_database", lambda: nullcontext("controlled"))
    monkeypatch.setattr(driver, "child", child)
    assert driver.run(frozen, args) == 1
    report = driver.read_json(output / "summary.json")
    assert report["decision"] == "incomplete" and report["totals"] == {"win": 0, "loss": 0, "tie": 1, "incomplete": 1}
    assert report["outcome_fragments"] == ["outcomes.jsonl.worker-0.partial"]
    assert (output / report["outcome_fragments"][0]).read_bytes() == fragment
    assert outcomes.read_bytes().endswith(b"\n")
    rows = driver.read_jsonl(outcomes)
    assert len(rows) == 4 and [row for row in rows if row["trial"] != interrupted] == intact
    recovered, = [row for row in report["trials"] if row["trial"] == interrupted]
    assert recovered["status"] == "invalid" and recovered["missing"] == ["missing_terminal_worker_record"]
    assert all(recovered[key] == rows[-1][key] for key in recovered if key != "verdicts")
    for role, charge in (("agent", 17), ("judge", 5)):
        assert recovered[f"{role}_known_microusd"] == charge
        assert recovered[f"{role}_unresolved_calls"] == int(ambiguous)
        assert recovered[f"{role}_microusd"] == (None if ambiguous else charge)


def test_malformed_complete_outcome_fails_closed(tmp_path):
    outcomes = tmp_path / "outcomes.jsonl"
    malformed = b'{"trial": "broken",}\n'
    outcomes.write_bytes(malformed)
    with pytest.raises(json.JSONDecodeError):
        driver.recover_outcomes([], tmp_path, [])
    assert outcomes.read_bytes() == malformed
    assert not list(tmp_path.glob("*.partial"))


@pytest.mark.parametrize("count", [0, 1], ids=["expected-zero", "unexpected-missing"])
def test_revocation_grades_the_committed_outcome_and_enforces_expected_reply_count(cases, count):
    case = cases["revoked-turn"]
    step = case.steps[0].model_copy(update={"expected_replies": count})
    case = case.model_copy(update={"steps": [step]})
    config = driver.PILOT_CONFIG
    state = dict(user_id="user", mode="fallback", enrollment_id="route", enrolled_at="before-intake",
                 account_ref="account", peer_ref="peer", conversation_id="chat", brief=None, preferences={},
                 paused=False, reset_source_at=None, reset_sequence=None)
    inbound = {"id": "inbound", "text": step.message}
    turn = dict(outcome="revoked", enrollment_id="route", execution_config=config,
                completed_at="after-intake", question=None, granted_at=None)
    missing, hard, misses = inspect_step(step, inbound, turn, [], state, state, [], [], [], [], config)
    assert not missing and not hard
    assert misses == (["no_linked_reply"] if count else [])

    events = []
    calls = Calls(plan(), monotonic() + 10, events.append, {"agent": 0, "judge": 1})
    grades = grade_case(case, [record(step, None, outcome="revoked", dispatches=0, committed={"mode": "fallback"})],
                        calls, fault="none")
    assert grades[0]["verdict"] == ("misses" if count else "meets")
    judge_calls = [entry for entry in events if entry["event"] == "call_entered"]
    assert len(judge_calls) == 1 - count
    if not count:
        evidence, = json.loads(judge_calls[0]["request"]["context"])["evidence"]
        assert evidence["outcome"] == "revoked" and evidence["reply_count"] == evidence["dispatch_count"] == 0
