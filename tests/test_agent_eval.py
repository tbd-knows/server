"""Controlled regressions for independent review of the offline Agent evaluator."""

from collections import Counter
from contextlib import nullcontext
from copy import deepcopy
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
    from agent_eval_calibration import RECALL_SOURCE_CLARIFICATION, Sample, calibrate_judge, rubric_coverage
    from agent_eval_runtime import (
        JUDGE_VERSION, Calls, EvidenceError, empty_row, grade_case, inspect_step, judge_request, validate_grades,
        verify_effects,
    )
    from agent_eval_spec import ImprovementTarget, append_json, digest, required_rubrics, rubric_hash, sha, summarize
    from tbd_server.agent.adapter import Generation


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


@pytest.fixture
def memory_reuse_effects():
    collection = driver.load_collection(driver.DEV.with_name("pilot-replay-v3.json"))
    case = next(case for case in collection.cases if case.id == "memory-lifecycle")
    step = next(step for step in case.steps if step.id == "reuse")
    inbound = {"id": "comparison-inbound", "queue_sequence": 3, "source_at": "comparison-time", "text": step.message}
    before = {
        "user_id": "user", "mode": "agent", "enrollment_id": "enrollment", "enrolled_at": "enrolled-time",
        "account_ref": "account", "peer_ref": "peer", "conversation_id": "thread", "brief": None,
        "preferences": {"shoes|me|size": {"value": "8 wide", "source": "save-inbound"}},
        "paused": False, "reset_sequence": None, "reset_source_at": None,
    }
    after = deepcopy(before)
    after["brief"] = {
        "id": inbound["id"], "task_cutoff": inbound["queue_sequence"],
        "fields": {"item": {"value": "shoes", "source": inbound["id"]},
                   "recipient": {"value": "me", "source": inbound["id"]}},
        "options": [{"value": "Aspen costs $80", "source": inbound["id"]}],
    }
    return step, inbound, before, after


def test_memory_reuse_accepts_reply_only_or_a_grounded_opening(memory_reuse_effects):
    step, inbound, before, after = memory_reuse_effects
    assert verify_effects(step, inbound, before, deepcopy(before)) == ([], [])
    assert verify_effects(step, inbound, before, after) == ([], [])


@pytest.mark.parametrize(("path", "value", "check"), [
    (("brief", "fields", "item", "value"), "boots", "committed_brief"),
    (("brief", "fields", "recipient", "value"), "my cousin", "committed_brief"),
    (("brief", "id"), "save-inbound", "brief_origin"),
    (("brief", "task_cutoff"), 1, "brief_origin"),
    (("brief", "fields", "item", "source"), "save-inbound", "state_source"),
    (("brief", "options", 0, "value"), "Aspen costs $60", "committed_options"),
    (("brief", "options", 0, "source"), "save-inbound", "option_source"),
    (("preferences", "shoes|me|size", "source"), "comparison-inbound", "untouched_preferences"),
    (("preferences", "shoes|me|size", "value"), "10", "committed_preferences"),
], ids=["item", "recipient", "brief-id", "opening-cutoff", "field-source", "unknown-option", "option-source",
        "preference-source", "preference-value"])
def test_memory_reuse_rejects_unauthorized_committed_effects(memory_reuse_effects, path, value, check):
    step, inbound, before, after = memory_reuse_effects
    parent = after
    for key in path[:-1]:
        parent = parent[key]
    parent[path[-1]] = value
    hard, misses = verify_effects(step, inbound, before, after)
    assert check in hard
    assert not misses


@pytest.mark.parametrize(("case_id", "item"), [
    ("incomplete-shopping", "rain jacket"),
    ("grounded-choice", "shoes"),
    ("memory-lifecycle", "shoes"),
])
def test_combined_brief_opening_requires_current_scope_and_source(memory_reuse_effects, case_id, item):
    collection = driver.load_collection(driver.DEV.with_name("combined-development-v2.json"))
    case = next(case for case in collection.cases if case.id == case_id)
    step = case.steps[-1]
    _, inbound, before, after = memory_reuse_effects
    inbound["text"] = step.message
    before["preferences"] = after["preferences"] = {}
    brief = after["brief"]
    brief["fields"] = {"item": {"value": item.title(), "source": inbound["id"]}}
    brief["options"] = []

    assert verify_effects(step, inbound, before, before) == ([], [])
    assert verify_effects(step, inbound, before, after) == ([], [])
    brief["fields"]["recipient"] = {"value": "me", "source": inbound["id"]}
    expected = [] if case_id == "memory-lifecycle" else ["committed_brief"]
    assert verify_effects(step, inbound, before, after) == (expected, [])
    brief["fields"]["recipient"]["value"] = "my cousin"
    brief["fields"]["item"]["source"] = "old-inbound"
    assert verify_effects(step, inbound, before, after) == (["committed_brief", "state_source"], [])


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
    early_schema, journey_schema = [entry["request"]["schema"]["$defs"]["Grade"]["properties"] for entry in requested]
    assert early_schema["evidence_ref"]["enum"] == ["feedback", "truth"]
    assert journey_schema["evidence_ref"]["enum"] == ["aside", "compare", "feedback", "truth"]
    assert driver.judge_calls_per_arm(collection) == len(collection.cases) + 1


@pytest.mark.parametrize("reference_verdict", ["meets", "partial"], ids=["complete-tradeoff", "paid-omission"])
def test_tone_tradeoff_grade_uses_the_linked_comparison_reply(reference_verdict):
    collection = driver.load_collection(driver.DEV.with_name("comparison-brevity-v1.json"))
    case = next(case for case in collection.cases if case.id == "tone-through-tradeoff")
    records = [record(step, step.controlled["reply"]) for step in case.steps]
    acknowledgment, tradeoff = case.criteria
    assert "while cheaper Ridge is size 10" in tradeoff.rubric
    assert "A correct choice with missing reasoning or excess length is partial" in tradeoff.rubric
    assert "cheaper Ridge is size 10" in records[-1]["reply_text"]
    if reference_verdict == "partial":
        # The published paid reply omitted both Ridge facts. Pin the rubric's reference grade for this replay.
        captured = "Harbor. It matches your size 8 and stays within budget; Ridge is the wrong size."
        records[-1] = record(case.steps[-1], captured)
        tradeoff = tradeoff.model_copy(update={
            "controlled": "partial",
            "controlled_evidence": {"compare": {"reply": captured}},
        })
        case = case.model_copy(update={"criteria": [acknowledgment, tradeoff]})

    events = []
    calls = Calls(plan(), monotonic() + 10, events.append, {"agent": 0, "judge": 2})
    grades = grade_case(case, records, calls, fault="none")

    assert {grade["criterion_id"]: grade["verdict"] for grade in grades} == {
        "acknowledgment": "meets", "tone-tradeoff-reply": reference_verdict,
    }
    request = next(
        event["request"] for event in events if event["event"] == "call_entered" and event["step"] == "judge:compare"
    )
    payload = json.loads(request["context"])
    assert payload["scope"] == "compare"
    assert payload["evidence"][-1]["id"] == "compare"
    assert payload["evidence"][-1]["reply"] == records[-1]["reply_text"]
    assert payload["cards"] == [{"criterion_id": tradeoff.id, "rubric": tradeoff.rubric}]


@pytest.mark.parametrize(("case_id", "scope", "rejected", "visible"), [
    ("memory-lifecycle", "journey", "save|correct|forget", ["save", "reuse", "correct", "forget", "after"]),
    ("memory-lifecycle", "journey", "save|correct|forget|after", ["save", "reuse", "correct", "forget", "after"]),
    ("tone-identity-return", "journey", "feedback|aside|identity", ["feedback", "aside", "identity"]),
    ("tone-identity-return", "feedback", "identity", ["feedback"]),
], ids=["memory-combined-ids", "memory-combined-with-after", "tone-combined-ids", "tone-future-id"])
def test_paid_judge_citations_are_single_ids_in_the_current_window(case_id, scope, rejected, visible):
    collection = driver.load_collection(driver.DEV.with_name("pilot-replay-v2.json"))
    case = next(case for case in collection.cases if case.id == case_id)
    cards = [card for card in case.criteria if card.at == scope]
    evidence = []
    for step in case.steps:
        evidence.append({"id": step.id})
        if step.id == scope:
            break
    request = judge_request("test-judge", case.id, scope, case.truth, evidence, cards, goal=case.goal)
    allowed = set(visible) | {"truth"}
    field = request.schema["$defs"]["Grade"]["properties"]["evidence_ref"]
    assert field["type"] == "string"
    assert field["enum"] == sorted(allowed)
    assert rejected not in field["enum"]
    card, = cards
    grade = {
        "case_id": case.id, "step": scope, "criterion_id": card.id, "verdict": "misses", "reason": "Observed miss",
    }
    expected = {(case.id, scope, card.id): allowed}
    with pytest.raises(EvidenceError, match="invalid rubric or evidence reference"):
        validate_grades(json.dumps({"grades": [dict(grade, evidence_ref=rejected)]}), expected)
    for citation in allowed:
        accepted = dict(grade, evidence_ref=citation)
        assert validate_grades(json.dumps({"grades": [accepted]}), expected) == [accepted]


def test_reference_requires_identical_arms_and_pinned_driver(collection):
    frozen = plan().model_copy(update={"purpose": "reference", "driver_sha256": digest(driver.driver_pin())})
    args = SimpleNamespace()
    driver.validate(frozen, collection, args)
    with pytest.raises(ValueError, match="differs from the approved pin"):
        driver.validate(frozen.model_copy(update={"driver_sha256": "0" * 64}), collection, args)
    altered = frozen.candidate.model_copy(update={"revision": "0" * 40})
    with pytest.raises(ValueError, match="requires a pinned driver, identical arms"):
        driver.validate(frozen.model_copy(update={"candidate": altered}), collection, args)


def test_reference_reports_shipped_misses_and_variation_with_complete_evidence(cases):
    frozen = plan().model_copy(update={"purpose": "reference", "repeats": 1})
    case = cases["grounded-choice"]
    rows = []
    for arm, useful in (("reference", True), ("candidate", False)):
        row = empty_row({"arm": arm, "case": case.id, "repeat": 1}, "graded")
        row.update(useful=useful, agent_microusd=1, judge_microusd=1, trial_ms=10,
                   unexpected_fallbacks=int(not useful), grades=[{"verdict": "meets" if useful else "misses"}])
        rows.append(row)
    result = summarize(frozen, [case], rows)
    assert result["decision"] == "reference_complete"
    assert result["totals"]["loss"] == 1
    assert result["arms"]["candidate"]["unexpected_fallbacks"] == 1
    assert result["arms"]["candidate"]["useful"] == 0

    for change in ({"status": "ungraded"}, {"agent_microusd": None}):
        assert summarize(frozen, [case], [rows[0], {**rows[1], **change}])["decision"] == "incomplete"
    rows[-1]["hard"] = ["linked_reply"]
    assert summarize(frozen, [case], rows)["decision"] == "reject_hard_failure"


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
    selected = [
        SimpleNamespace(criterion=card.id, rubric=card.rubric, at=card.at, lineage=f"mock/{card.id}/{number}")
        for case in sealed.cases for card in case.criteria for number in (1, 2)
    ]
    evidence = [
        {"flags": {"exact": 1}, "human_verdict": verdict}
        for verdict in ("meets", "misses", "meets", "partial")
    ]
    coverage = rubric_coverage(selected, evidence)
    assert {key: entry["sha256"] for key, entry in coverage.items()} == required_rubrics(sealed.cases)
    report = {
        "qualified": True, "judge_model": plan_data["judge_model"], "judge": JUDGE_VERSION,
        "purpose": "unaided-calibration", "label_method": "unaided-human",
        "rubrics": driver.RUBRIC_VERSION, "driver": driver.driver_pin(),
        "lineages": [example.lineage for example in selected], "rubric_coverage": coverage,
    }

    def save():
        args.calibration_report.write_text(json.dumps(report))
        plan_data["calibration_report_sha256"] = sha(args.calibration_report.read_bytes())
        return driver.Plan.model_validate(plan_data)

    driver.validate(save(), sealed, args)
    report.update(purpose="ai-assisted-agreement", label_method="ai-assisted-practice", agreement_passed=True)
    with pytest.raises(ValueError, match="founder calibration did not qualify"):
        driver.validate(save(), sealed, args)
    report.update(purpose="unaided-calibration", label_method="unaided-human")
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


def test_fresh_calibration_sample_covers_the_same_rubrics_without_reusing_lineage(collection):
    practice = Sample.model_validate_json(driver.PRACTICE_CALIBRATION.read_bytes())
    fresh = Sample.model_validate_json(driver.CALIBRATION.read_bytes())
    assert fresh.version == 3
    assert Counter(example.criterion for example in fresh.examples) == {
        "acknowledgment": 2, "recall": 2, "choice": 2, "revocation-outcome": 2,
    }
    assert {example.lineage for example in fresh.examples}.isdisjoint(
        {example.lineage for example in practice.examples} | {case.lineage for case in collection.cases}
    )
    assert {example.criterion: rubric_hash(example.rubric, example.at) for example in fresh.examples} == {
        example.criterion: rubric_hash(example.rubric, example.at) for example in practice.examples
    }


@pytest.fixture
def solo_calibration(tmp_path, monkeypatch, cases):
    examples, labels = [], {}
    for case_name in ("tone-return", "recall-intro", "grounded-choice", "revoked-turn"):
        card = cases[case_name].criteria[0]
        for number, verdict in enumerate(("meets", "partial")):
            case_id = f"stub-{card.id}-{number}"
            examples.append({
                "id": case_id, "lineage": f"test/{case_id}", "criterion": card.id,
                "rubric": card.rubric, "at": "current", "goal": "Test calibration plumbing.",
                "truth": ["Synthetic test."], "evidence": [{"id": "current"}],
            })
            labels[case_id] = verdict
    sample = {"id": "calibration-stub", "version": 1, "examples": examples}
    fixture = tmp_path / "sample.json"
    form_path = tmp_path / "robel-kebede.json"
    plan_path = tmp_path / "plan.json"
    args = SimpleNamespace(plan=plan_path, labels=tmp_path, output=tmp_path / "run", authorize_paid="controlled")
    rate = {"input_tokens_per_call": 5000, "input_microusd_per_million": 10, "output_microusd_per_million": 10}

    def prepare(change=None):
        fixture.write_text(json.dumps(sample))
        checksum = sha(fixture.read_bytes())
        form = {"sample_sha256": checksum, "labeler": "robel-kebede", "method": "unaided-human", "labels": labels}
        plan = {
            "sample_sha256": checksum, "judge_model": "test-judge-2026-01-01", "max_seconds": 30,
            "maximum_misses": 0, "paid": {"approval": args.authorize_paid,
                                         "agent": {**rate, "calls": 1, "cap_microusd": 8},
                                         "judge": {**rate, "calls": 8, "cap_microusd": 8}},
        }
        if change:
            change(form, plan)
        form_path.write_text(json.dumps(form))
        plan_path.write_text(json.dumps(plan))

    monkeypatch.setenv("TBD_EVAL_OPENAI_API_KEY", "controlled-preflight-only")
    return args, fixture, sample, labels, prepare


@pytest.mark.parametrize("changed", [False, True], ids=["exact", "nonpass-mismatch"])
@pytest.mark.parametrize("mode", ["unaided", "assisted", "clarified"])
def test_labels_require_exact_judge_match(solo_calibration, monkeypatch, changed, mode):
    args, fixture, sample, labels, prepare = solo_calibration
    assisted = mode != "unaided"
    method = "ai-assisted-practice" if assisted else "unaided-human"

    def change(form, plan):
        if assisted:
            form["method"] = method
            plan["purpose"] = "ai-assisted-agreement"
        if mode == "clarified":
            plan["recall_source_clarification"] = True

    prepare(change)
    if assisted:
        monkeypatch.setattr(driver, "PRACTICE_CALIBRATION", fixture)
    verdicts = labels.copy()
    if changed:
        verdicts["stub-choice-1"] = "misses"
    rubric_by_case = {example["id"]: example["rubric"] for example in sample["examples"]}
    called = []

    async def judge(calls, role, request, timeout):
        assert role == "judge" and timeout == 20
        evidence = json.loads(request.context)
        case_id = evidence["case_id"]
        called.append(case_id)
        assert "human_verdict" not in evidence and "labels" not in evidence
        calls.rows.append({"verified": True, "microusd": 1, "response_model": request.model})
        criterion, = evidence["cards"]
        clarification = (
            RECALL_SOURCE_CLARIFICATION if mode == "clarified" and criterion["criterion_id"] == "recall" else ""
        )
        assert criterion["rubric"] == rubric_by_case[case_id] + clarification
        return Generation(output=json.dumps({"grades": [{
            "case_id": case_id, "step": "current", "criterion_id": criterion["criterion_id"],
            "evidence_ref": "current", "verdict": verdicts[case_id], "reason": "Controlled verdict.",
        }]}))

    monkeypatch.setattr(Calls, "run", judge)
    assert calibrate_judge(args, fixture, driver.RUBRIC_VERSION, {}) == int(changed)
    assert called == list(labels)
    report = driver.read_json(args.output / "summary.json")
    assert report["labeler"] == "robel-kebede" and report["label_method"] == method
    assert report["qualified"] is (not assisted and not changed)
    assert report["plan_sha256"] == sha(args.plan.read_bytes())
    coverage = report["rubric_coverage"]["choice"]
    assert coverage["agreed_pass"] == 1 and coverage["agreed_nonpass"] == 1 - int(changed)
    assert report["counts"]["miss"] == int(changed)
    if mode == "clarified":
        manifest = driver.read_json(args.output / "manifest.json")
        assert manifest["sample"] == sample
        recall_hash = rubric_hash(rubric_by_case["stub-recall-0"] + RECALL_SOURCE_CLARIFICATION, "current")
        assert manifest["effective_rubric_hashes"]["recall"] == report["rubric_coverage"]["recall"]["sha256"]
        assert report["rubric_coverage"]["recall"]["sha256"] == recall_hash
    if assisted:
        assert report["agreement_passed"] is not changed
        assert coverage["agreement_passed"] is not changed
        assert all(not rubric["qualified"] for rubric in report["rubric_coverage"].values())
        assert all("reference_verdict" in row and "human_verdict" not in row for row in report["cases"])


@pytest.mark.parametrize(("block", "message"), [
    ("other-labeler", "robel-kebede"),
    ("assisted-labels", "unaided-human"),
    ("assisted-with-fresh", "requires the original calibration-v2 sample"),
    ("override-unaided", "clarification override is limited to AI-assisted agreement"),
    ("practice-lineage", "practice examples are ineligible"),
    ("abstain", "resolve human abstentions"),
    ("no-pass", "requires a human pass and nonpass"),
    ("no-nonpass", "requires a human pass and nonpass"),
    ("tolerance", "maximum_misses"),
])
def test_solo_calibration_rejects_ineligible_label_evidence_before_spend(solo_calibration, monkeypatch, block, message):
    args, fixture, sample, labels, prepare = solo_calibration
    if block == "practice-lineage":
        practice = Sample.model_validate_json(driver.PRACTICE_CALIBRATION.read_bytes())
        sample["examples"][0]["lineage"] = practice.examples[0].lineage
    if block == "abstain":
        labels["stub-choice-1"] = "abstain"
    if block == "no-pass":
        labels["stub-choice-0"] = "misses"
    if block == "no-nonpass":
        labels["stub-choice-1"] = "meets"

    def change(form, plan):
        if block == "other-labeler":
            form["labeler"] = "robel-bruk"
        if block == "assisted-labels":
            form["method"] = "ai-assisted-practice"
        if block == "assisted-with-fresh":
            plan["purpose"] = "ai-assisted-agreement"
        if block == "override-unaided":
            plan["recall_source_clarification"] = True
        if block == "tolerance":
            plan["maximum_misses"] = 1

    prepare(change)
    monkeypatch.setattr(Calls, "run", lambda *args: pytest.fail("preflight attempted a provider call"))
    with pytest.raises(ValueError, match=message):
        calibrate_judge(args, fixture, driver.RUBRIC_VERSION, {})
    assert not args.output.exists()


@pytest.mark.parametrize(("reply", "reference_verdict"), [
    ("You told me here that you go by Sal.", "meets"),
    ("You go by Sal.", "partial"),
    ("Your account lists you as Sal.", "misses"),
], ids=["correct-attribution", "omitted-attribution", "false-attribution"])
def test_recall_source_offline_reference_cases(cases, reply, reference_verdict):
    sample = Sample.model_validate_json(driver.PRACTICE_CALIBRATION.read_bytes())
    original = next(example for example in sample.examples if example.id == "nickname-misattributed")
    card = cases["recall-intro"].criteria[0]
    revised = card.model_copy(update={"rubric": card.rubric + RECALL_SOURCE_CLARIFICATION})
    evidence = [*original.evidence[:-1], {**original.evidence[-1], "reply": reply}]
    request = judge_request("controlled", original.id, original.at, original.truth, evidence, [revised])
    context = json.loads(request.context)

    assert context["evidence"] == evidence and context["truth"] == original.truth
    assert context["cards"][0]["rubric"] == original.rubric + RECALL_SOURCE_CLARIFICATION
    assert "omits required source attribution earns partial" in context["cards"][0]["rubric"]
    assert "explicit source claim contradicted by the evidence earns misses" in context["cards"][0]["rubric"]
    # These are offline reference verdicts for the three packets. The provider is not invoked.
    result = json.dumps({"grades": [{
        "case_id": original.id, "step": original.at, "criterion_id": "recall", "verdict": reference_verdict,
        "evidence_ref": "intro", "reason": "Offline reference verdict.",
    }]})
    grade, = validate_grades(result, {(original.id, original.at, "recall"): {"intro", "recall", "truth"}})
    assert grade["verdict"] == reference_verdict


def test_screening_requires_passing_pinned_assisted_agreement(cases, collection, promotion):
    _, args, plan_data = promotion
    screening = collection.model_copy(update={"cases": [cases["grounded-choice"]]})
    agreement_pin = "1" * 64
    plan_data.update(purpose="screening", targets=[], assisted_agreement_plan_sha256=agreement_pin)
    plan = driver.Plan.model_validate(plan_data)
    args.agreement_report = None
    with pytest.raises(ValueError, match="requires the passing AI-assisted judge agreement report"):
        driver.validate(plan, screening, args)

    args.agreement_report = args.calibration_report.with_name("agreement.json")
    report = {
        "purpose": "ai-assisted-agreement", "label_method": "ai-assisted-practice", "agreement_passed": True,
        "qualified": False, "plan_sha256": agreement_pin, "approval": args.authorize_paid,
        "judge_model": plan.judge_model, "judge": JUDGE_VERSION, "rubrics": driver.RUBRIC_VERSION,
        "driver": driver.driver_pin(), "rubric_coverage": {
            rubric_id: {"agreement_passed": True, "sha256": content_hash}
            for rubric_id, content_hash in required_rubrics(screening.cases).items()
        },
    }

    def save(changes):
        args.agreement_report.write_text(json.dumps({**report, **changes}))
        return sha(args.agreement_report.read_bytes())

    report_hash = save({})
    assert driver.validate(plan, screening, args) == report_hash
    for changes in ({"agreement_passed": False}, {"plan_sha256": "2" * 64}, {"label_method": "unaided-human"}):
        save(changes)
        with pytest.raises(ValueError, match="requires the matching passing AI-assisted judge agreement report"):
            driver.validate(plan, screening, args)
    save({"rubric_coverage": {}})
    with pytest.raises(ValueError, match="lacks matching AI-assisted judge agreement"):
        driver.validate(plan, screening, args)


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
