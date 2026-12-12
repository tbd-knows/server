"""Evaluate the read-only judge against Robel Kebede's pinned labels."""

import asyncio
from collections import Counter
from time import monotonic
from typing import Literal

from pydantic import PositiveInt, ValidationError

from agent_eval_runtime import (
    Calls, EvidenceError, JUDGE_OUTPUT_LIMIT, JUDGE_TIMEOUT, JUDGE_VERSION, judge_evidence_ids, judge_request,
    validate_grades,
)
from agent_eval_spec import (
    Criterion, Paid, Spec, Verdict, append_json, digest, distinct, rubric_hash, sha, write_json,
)

LABELER = "robel-kebede"
NONPASS = ("partial", "misses")
RECALL_SOURCE_CLARIFICATION = (
    " A correct answer that omits required source attribution earns partial if that is its only defect."
    " When source attribution is required, an explicit source claim contradicted by the evidence earns misses."
)


class Example(Spec):
    id: str
    lineage: str
    criterion: str
    rubric: str
    at: str = "journey"
    goal: str
    truth: list[str]
    evidence: list[dict]


class Sample(Spec):
    id: str
    version: PositiveInt
    examples: list[Example]


class Labels(Spec):
    labeler: Literal["robel-kebede"]
    method: Literal["unaided-human", "ai-assisted-practice"]
    sample_sha256: str
    labels: dict[str, Verdict]


class CalibrationPlan(Spec):
    purpose: Literal["unaided-calibration", "ai-assisted-agreement"] = "unaided-calibration"
    judge_model: str
    sample_sha256: str
    max_seconds: PositiveInt
    paid: Paid
    maximum_misses: Literal[0]
    recall_source_clarification: bool = False


def rubric_coverage(examples, rows):
    coverage = {}
    for example, row in zip(examples, rows, strict=True):
        pin = rubric_hash(example.rubric, example.at)
        entry = coverage.setdefault(example.criterion, {
            "sha256": pin, "counts": Counter(), "agreed_pass": 0, "agreed_nonpass": 0,
        })
        if entry["sha256"] != pin:
            raise ValueError(f"conflicting calibration definitions for rubric {example.criterion}")
        entry["counts"].update(row["flags"])
        if row["flags"]["exact"] and not row["flags"].get("unqualified_attempt"):
            entry["agreed_pass"] += int(row["human_verdict"] == "meets")
            entry["agreed_nonpass"] += int(row["human_verdict"] in NONPASS)
    for entry in coverage.values():
        counts = entry["counts"]
        entry["qualified"] = (
            entry["agreed_pass"] > 0 and entry["agreed_nonpass"] > 0
            and not any(counts[key] for key in ("miss", "abstain", "unqualified_attempt"))
        )
    return coverage


def calibrate_judge(args, fixture, rubrics, driver):
    from agent_eval import DEV, PRACTICE_CALIBRATION, check_model, load_collection, output_dir, require_paid

    plan_bytes = args.plan.read_bytes()
    plan = CalibrationPlan.model_validate_json(plan_bytes)
    assisted = plan.purpose == "ai-assisted-agreement"
    if plan.recall_source_clarification and not assisted:
        raise ValueError("the recall clarification override is limited to AI-assisted agreement")
    require_paid(plan.paid.approval, args.authorize_paid)
    check_model(plan.judge_model)
    sample_bytes = fixture.read_bytes()
    if sha(sample_bytes) != plan.sample_sha256:
        raise ValueError("calibration examples differ from the pin")
    sample = Sample.model_validate_json(sample_bytes)
    examples = [
        example.model_copy(update={"rubric": example.rubric + RECALL_SOURCE_CLARIFICATION})
        if plan.recall_source_clarification and example.criterion == "recall" else example
        for example in sample.examples
    ]
    distinct(example.id for example in sample.examples)
    distinct(example.lineage for example in sample.examples)
    pins = {}
    for example in examples:
        distinct(item["id"] for item in example.evidence)
        if example.at != "journey" and example.at != example.evidence[-1]["id"]:
            raise ValueError("calibration turn evidence must end in the declared scope")
        pin = rubric_hash(example.rubric, example.at)
        if pins.setdefault(example.criterion, pin) != pin:
            raise ValueError(f"conflicting calibration definitions for rubric {example.criterion}")
    lineages = {example.lineage for example in sample.examples}
    if lineages & {case.lineage for case in load_collection(DEV).cases}:
        raise ValueError("calibration lineage overlaps development")
    practice_bytes = PRACTICE_CALIBRATION.read_bytes()
    practice = Sample.model_validate_json(practice_bytes)
    if assisted and sample_bytes != practice_bytes:
        raise ValueError("AI-assisted agreement requires the original calibration-v2 sample")
    if not assisted and lineages & {example.lineage for example in practice.examples}:
        raise ValueError("AI-assisted practice examples are ineligible for calibration")
    form = Labels.model_validate_json((args.labels / f"{LABELER}.json").read_bytes())
    expected_method = "ai-assisted-practice" if assisted else "unaided-human"
    if form.method != expected_method:
        raise ValueError(f"{plan.purpose} requires {expected_method} labels")
    case_ids = {example.id for example in sample.examples}
    if form.labels.keys() != case_ids or form.sample_sha256 != plan.sample_sha256:
        raise ValueError("Robel Kebede's labels must fully cover the pinned sample")
    if "abstain" in form.labels.values():
        raise ValueError("resolve human abstentions before calibration")
    by_rubric = {criterion: set() for criterion in pins}
    for example in sample.examples:
        by_rubric[example.criterion].add(form.labels[example.id])
    for criterion, verdicts in by_rubric.items():
        if "meets" not in verdicts or not verdicts.intersection(NONPASS):
            raise ValueError(f"rubric {criterion} requires a human pass and nonpass")
    budget = plan.paid.judge
    if budget.reserve(JUDGE_OUTPUT_LIMIT) > budget.cap_microusd or budget.calls < len(sample.examples):
        raise ValueError("calibration budget does not cover the frozen sample")
    output = output_dir(args.output)
    frozen = {"plan": plan.model_dump(), "plan_sha256": sha(plan_bytes), "sample": sample.model_dump(),
              "labeler": form.labeler, "label_method": form.method, "labels_sha256": digest(form.model_dump()),
              "rubrics": rubrics, "judge": JUDGE_VERSION, "driver": driver}
    if plan.recall_source_clarification:
        frozen["effective_rubric_hashes"] = pins
    write_json(output / "manifest.json", {**frozen, "manifest_sha256": digest(frozen)})
    calls = Calls(plan, monotonic() + plan.max_seconds, lambda event: append_json(output / "attempts.jsonl", event),
                  {"agent": 0, "judge": budget.calls})
    rows = []
    for example in examples:
        calls.trial, calls.step, calls.active = example.id, f"judge:{example.at}", {}
        evidence_refs = judge_evidence_ids(example.evidence)
        card = Criterion(id=example.criterion, at=example.at, rubric=example.rubric)
        request = judge_request(plan.judge_model, example.id, example.at, example.truth, example.evidence,
                                [card], goal=example.goal)
        expected = form.labels[example.id]
        start = len(calls.rows)
        grade = None
        try:
            result = asyncio.run(calls.run("judge", request, JUDGE_TIMEOUT))
            if result.output:
                grade = validate_grades(result.output, {(example.id, example.at, example.criterion): evidence_refs})[0]
        except (ValidationError, EvidenceError):
            pass
        except Exception as error:
            calls.event("calibration_error", error=type(error).__name__)
        attempt = calls.rows[start] if len(calls.rows) > start else {}
        verdict = grade["verdict"] if grade else "abstain"
        flags = Counter({
            "exact": int(verdict == expected),
            "false_pass": int(verdict == "meets" and expected in NONPASS),
            "miss": int(verdict != expected),
            "abstain": int(verdict == "abstain"),
            "unqualified_attempt": int(not attempt.get("verified") or attempt.get("microusd") is None
                                       or attempt.get("response_model") != plan.judge_model),
        })
        rows.append({"case": example.id, "criterion": example.criterion, "human_verdict": expected,
                     "judge": verdict, "judge_microusd": attempt.get("microusd"), "flags": flags})
    coverage = rubric_coverage(examples, rows)
    totals = Counter()
    for entry in coverage.values():
        totals.update(entry["counts"])
    passed = all(entry["qualified"] for entry in coverage.values())
    if assisted:
        for entry in coverage.values():
            entry["agreement_passed"] = entry["qualified"]
            entry["qualified"] = False
        for row in rows:
            row["reference_verdict"] = row.pop("human_verdict")
    spend = [row["judge_microusd"] for row in rows]
    report = {
        "purpose": plan.purpose, "qualified": passed and not assisted, "plan_sha256": sha(plan_bytes),
        "approval": plan.paid.approval, "judge": JUDGE_VERSION, "judge_model": plan.judge_model, "rubrics": rubrics,
        "labeler": form.labeler, "label_method": form.method,
        "driver": driver, "manifest_sha256": digest(frozen), "lineages": sorted(lineages), "counts": totals,
        "rubric_coverage": coverage, "cases": rows, "judge_microusd": None if None in spend else sum(spend),
    }
    if assisted:
        report["agreement_passed"] = passed
    write_json(output / "summary.json", report)
    status = f"AI-assisted judge agreement passed={passed}" if assisted else f"Calibration qualified={passed}"
    print(f"{status}. Report {output / 'summary.json'}")
    return 0 if passed else 1
