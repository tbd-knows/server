"""Calibrate the read-only judge against two independently submitted label files."""

import asyncio
from collections import Counter
from time import monotonic

from pydantic import Field, PositiveInt, ValidationError

from agent_eval_runtime import (
    Calls, EvidenceError, JUDGE_INSTRUCTIONS, JUDGE_OUTPUT_LIMIT, JUDGE_TIMEOUT, JUDGE_VERSION, validate_grades,
)
from agent_eval_spec import (
    FOUNDER_IDS, Grades, Paid, Spec, Verdict, append_json, digest, distinct, encode, sha, write_json,
)
from tbd_server.agent.adapter import InferenceRequest


class Example(Spec):
    id: str
    lineage: str
    criterion: str
    rubric: str
    goal: str
    truth: list[str]
    evidence: list[dict]


class Sample(Spec):
    id: str
    version: PositiveInt
    examples: list[Example]


class Labels(Spec):
    labeler: str
    sample_sha256: str
    labels: dict[str, Verdict]


class CalibrationPlan(Spec):
    judge_model: str
    sample_sha256: str
    max_seconds: PositiveInt
    paid: Paid
    maximum_misses: int = Field(ge=0)


def calibrate_judge(args, fixture, rubrics, driver):
    from agent_eval import DEV, check_model, load_collection, output_dir, require_paid

    plan = CalibrationPlan.model_validate_json(args.plan.read_bytes())
    require_paid(plan.paid.approval, args.authorize_paid)
    check_model(plan.judge_model)
    if sha(fixture.read_bytes()) != plan.sample_sha256:
        raise ValueError("calibration examples differ from the pin")
    sample = Sample.model_validate_json(fixture.read_bytes())
    distinct(example.id for example in sample.examples)
    distinct(example.lineage for example in sample.examples)
    lineages = {example.lineage for example in sample.examples}
    if lineages & {case.lineage for case in load_collection(DEV).cases}:
        raise ValueError("calibration lineage overlaps development")
    founders = [
        Labels.model_validate_json((args.labels / f"{founder}.json").read_bytes())
        for founder in sorted(FOUNDER_IDS)
    ]
    case_ids = {example.id for example in sample.examples}
    if {f.labeler for f in founders} != FOUNDER_IDS or any(
        f.labels.keys() != case_ids or f.sample_sha256 != plan.sample_sha256 for f in founders
    ):
        raise ValueError("the two independent founder files must fully label the pinned sample")
    budget = plan.paid.judge
    if budget.reserve(JUDGE_OUTPUT_LIMIT) > budget.cap_microusd or budget.calls < len(sample.examples):
        raise ValueError("calibration budget does not cover the frozen sample")
    consensus = {identifier: founders[0].labels[identifier] for identifier in case_ids
                 if founders[0].labels[identifier] == founders[1].labels[identifier]}
    if {"meets", "misses"} - set(consensus.values()):
        raise ValueError("calibration requires at least one independent pass and one miss in agreement")

    output = output_dir(args.output)
    frozen = {"plan": plan.model_dump(), "sample": sample.model_dump(),
              "founder_label_pins": {f.labeler: digest(f.model_dump()) for f in founders},
              "rubrics": rubrics, "judge": JUDGE_VERSION, "driver": driver}
    write_json(output / "manifest.json", {**frozen, "manifest_sha256": digest(frozen)})
    calls = Calls(plan, monotonic() + plan.max_seconds, lambda event: append_json(output / "attempts.jsonl", event),
                  {"agent": 0, "judge": budget.calls})
    rows = []
    metrics = {}
    for example in sample.examples:
        calls.trial, calls.step, calls.active = example.id, "judge", {}
        evidence_refs = {e["id"] for e in example.evidence} | {"truth"}
        case = example.model_dump(exclude={"lineage"})
        request = InferenceRequest(plan.judge_model, JUDGE_INSTRUCTIONS, encode({
            "goal": case["goal"], "truth": case["truth"],
            "cards": [{"case_id": example.id, "step": "journey", "criterion_id": example.criterion,
                       "rubric": example.rubric, "evidence": example.evidence}],
        }), Grades.model_json_schema(), JUDGE_OUTPUT_LIMIT)
        expected = consensus.get(example.id)
        start = len(calls.rows)
        grade = None
        try:
            result = asyncio.run(calls.run("judge", request, JUDGE_TIMEOUT))
            if result.output:
                grade = validate_grades(result.output, {(example.id, "journey", example.criterion): evidence_refs})[0]
        except (ValidationError, EvidenceError):
            pass
        except Exception as error:
            calls.event("calibration_error", error=type(error).__name__)
        attempt = calls.rows[start] if len(calls.rows) > start else {}
        verdict = grade["verdict"] if grade else "abstain"
        flags = Counter({
            "agreed": int(expected is not None and expected != "abstain"),
            "disputed": int(expected is None or expected == "abstain"),
            "exact": int(verdict == expected and verdict != "abstain"),
            "false_pass": int(verdict == "meets" and expected in ("partial", "misses")),
            "miss": int(verdict != expected and expected not in (None, "abstain")),
            "abstain": int(verdict == "abstain"),
            "unqualified_attempt": int(not attempt.get("verified") or attempt.get("microusd") is None
                                       or attempt.get("response_model") != plan.judge_model),
        })
        metrics.setdefault(example.criterion, Counter()).update(flags)
        rows.append({"case": example.id, "criterion": example.criterion, "founder_consensus": expected,
                     "judge": verdict, "judge_microusd": attempt.get("microusd"), **flags})
    totals = Counter()
    for counts in metrics.values():
        totals.update(counts)
    qualified = not any(totals[key] for key in ("disputed", "false_pass", "abstain", "unqualified_attempt"))
    qualified = qualified and totals["miss"] <= plan.maximum_misses
    spend = [row["judge_microusd"] for row in rows]
    report = {
        "qualified": qualified, "judge": JUDGE_VERSION, "judge_model": plan.judge_model, "rubrics": rubrics,
        "driver": driver, "manifest_sha256": digest(frozen), "lineages": sorted(lineages), "counts": totals,
        "criteria": metrics, "cases": rows, "judge_microusd": None if None in spend else sum(spend),
    }
    write_json(output / "summary.json", report)
    print(f"Calibration qualified={qualified}. Report {output / 'summary.json'}")
    return 0 if qualified else 1
