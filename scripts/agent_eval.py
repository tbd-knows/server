"""Run a frozen local Agent comparison or calibrate its semantic judge."""

import argparse
from contextlib import contextmanager
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from time import monotonic

from agent_eval_runtime import JUDGE_OUTPUT_LIMIT, JUDGE_VERSION, account_for_attempts, empty_row, run_worker
from agent_eval_spec import (
    BUILD_BASE, CONTROLLED_JUDGE, DESIGN, SHIPPED, Collection, Plan, append_json, digest, distinct, read_json,
    read_jsonl, required_rubrics, sha, summarize, write_json,
)
from run_database_tests import disposable_database

DRIVER = Path(__file__).resolve()
ROOT = DRIVER.parents[1]
DEV = ROOT / "tests/fixtures/agent_eval/development-v2.json"
CALIBRATION = ROOT / "tests/fixtures/agent_eval/calibration-v3.json"
PRACTICE_CALIBRATION = ROOT / "tests/fixtures/agent_eval/calibration-v2.json"
RUBRIC_VERSION = "agent-improvement-rubrics-v2"
METRICS_VERSION = "paired-useful-and-hard-gates-v2"
RUNNER_VERSION = "disposable-postgres-agent-v2"
PILOT_HASH = "dfc144268e1fc6d40dedc6af9f0b5f9f43a7ea1adb60ed5698edf6757f0fd171"
PILOT_CONFIG = {
    "model": "gpt-5.4-mini-2026-03-17", "adapter": "openai-responses-v1",
    "prompt": 17, "context": 11, "schema": 1, "store": False, "attempts": 2, "deadline": 24,
    "lease": 10, "max_output": 1200, "prompt_bytes": 16000, "skew": 2.0, "brief_age": 604800.0,
}


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def driver_pin():
    paths = [*DRIVER.parent.glob("agent_eval*.py"), DRIVER.parent / "run_database_tests.py"]
    return {path.name: sha(path.read_bytes()) for path in sorted(paths)}


def output_dir(path):
    # A fresh, permission-restricted directory keeps full synthetic traces separate from the report.
    path = path.resolve()
    path.mkdir(mode=0o700, parents=True, exist_ok=False)
    return path


def require_paid(approved, actual):
    if not approved or approved != actual or not os.environ.get("TBD_EVAL_OPENAI_API_KEY"):
        raise ValueError("paid execution requires the manifest approval via --authorize-paid and the approved test key")


def check_model(model):
    if not re.fullmatch(r"[a-z0-9.-]+-\d{4}-\d{2}-\d{2}", model):
        raise ValueError("paid models must use an exact dated snapshot")


def load_collection(path):
    collection = Collection.model_validate_json(path.read_bytes())
    collection.check()
    return collection


def judge_calls_per_arm(collection):
    return sum(len(case.judge_windows) for case in collection.cases)


def validate_targets(plan, cases):
    by_id = {case.id: {card.id for card in case.criteria} for case in cases}
    selected = {}
    for target in plan.targets:
        if target.case not in by_id or (target.criterion is not None and target.criterion not in by_id[target.case]):
            raise ValueError("improvement target is outside the frozen schedule")
        scoped = selected.setdefault(target.case, set())
        if target.criterion in scoped or None in scoped or (target.criterion is None and scoped):
            raise ValueError("duplicate or overlapping improvement targets")
        scoped.add(target.criterion)
    if plan.purpose == "promotion" and not selected:
        raise ValueError("promotion requires frozen improvement targets")


def require_assisted_agreement(plan, collection, report_path):
    if plan.purpose != "screening" or not plan.paid:
        raise ValueError("AI-assisted judge agreement is limited to paid screening")
    if report_path is None:
        raise ValueError("screening requires the passing AI-assisted judge agreement report")
    data = report_path.read_bytes()
    report = json.loads(data)
    if (report.get("purpose") != "ai-assisted-agreement"
            or report.get("label_method") != "ai-assisted-practice"
            or report.get("agreement_passed") is not True or report.get("qualified") is not False
            or report.get("plan_sha256") != plan.assisted_agreement_plan_sha256
            or report.get("approval") != plan.paid.approval or report.get("judge_model") != plan.judge_model
            or report.get("judge") != JUDGE_VERSION or report.get("rubrics") != RUBRIC_VERSION
            or report.get("driver") != driver_pin()):
        raise ValueError("screening requires the matching passing AI-assisted judge agreement report")
    coverage = report.get("rubric_coverage", {})
    for rubric_id, content_hash in required_rubrics(collection.cases).items():
        entry = coverage.get(rubric_id, {})
        if entry.get("agreement_passed") is not True or entry.get("sha256") != content_hash:
            raise ValueError(f"screening rubric {rubric_id} lacks matching AI-assisted judge agreement")
    return sha(data)


def validate(plan, collection, args):
    if (plan.purpose == "promotion") != (collection.split == "promotion"):
        raise ValueError("only promotion runs can open a sealed promotion collection")
    if plan.purpose == "reference" and (
        not plan.driver_sha256 or plan.reference != plan.candidate or plan.targets
    ):
        raise ValueError("reference measurement requires a pinned driver, identical arms, and no improvement targets")
    if plan.driver_sha256 and plan.driver_sha256 != digest(driver_pin()):
        raise ValueError("eval driver differs from the approved pin")
    if plan.reference.revision == SHIPPED and (
        plan.reference.config != PILOT_CONFIG or plan.reference.instructions_sha256 != PILOT_HASH
    ):
        raise ValueError("shipped pilot profile or instruction pin differs")
    if plan.candidate.revision == SHIPPED and (
        plan.candidate.config != PILOT_CONFIG or plan.candidate.instructions_sha256 != PILOT_HASH
    ):
        raise ValueError("shipped candidate must use its recorded pilot profile")
    for name in ("reference", "candidate"):
        arm = getattr(plan, name)
        if (arm.fault == "none") != (arm.fault_case is None):
            raise ValueError("fault probes must name exactly one scheduled case")
        if arm.fault_case and arm.fault_case not in {case.id for case in collection.cases}:
            raise ValueError("fault case is outside the frozen schedule")
        if arm.fault != "none" and (plan.purpose != "qualification" or plan.paid):
            raise ValueError("fault injection is limited to controlled qualification")
        if arm.config.keys() != PILOT_CONFIG.keys() or arm.config["store"] is not False:
            raise ValueError("pin the full, stateless runner configuration")
    if plan.reference.config["model"] != plan.candidate.config["model"]:
        raise ValueError("use the same exact model for both arms")
    validate_targets(plan, collection.cases)
    if plan.paid:
        require_paid(plan.paid.approval, args.authorize_paid)
        check_model(plan.judge_model)
        for arm in (plan.reference, plan.candidate):
            check_model(arm.config["model"])
            if arm.config["adapter"] != "openai-responses-v1":
                raise ValueError("the paid path supports the recorded OpenAI adapter")
        for role, limit in (("agent", max(a.config["max_output"] for a in (plan.reference, plan.candidate))),
                            ("judge", JUDGE_OUTPUT_LIMIT)):
            budget = getattr(plan.paid, role)
            if budget.reserve(limit) > budget.cap_microusd:
                raise ValueError(f"{role} worst-case reservation exceeds the approved spend cap")
        if plan.paid.judge.calls < 2 * plan.repeats * judge_calls_per_arm(collection):
            raise ValueError("judge call budget does not cover the scheduled evidence windows")
    elif plan.judge_model != CONTROLLED_JUDGE:
        raise ValueError("a provider judge requires paid authorization")
    if plan.purpose == "promotion":
        if not plan.paid or collection.finalist != plan.candidate.revision or plan.cases:
            raise ValueError("promotion requires a frozen finalist, full holdout, and paid evidence")
        if plan.rule.minimum_wins < 1 or plan.rule.minimum_useful < 1:
            raise ValueError("promotion requires predeclared improvement and usefulness floors")
        if not args.calibration_report or sha(args.calibration_report.read_bytes()) != plan.calibration_report_sha256:
            raise ValueError("pin the founder calibration report before promotion")
        calibration = read_json(args.calibration_report)
        if (calibration.get("purpose") != "unaided-calibration" or calibration.get("label_method") != "unaided-human"
                or not calibration["qualified"] or calibration["judge_model"] != plan.judge_model
                or calibration["judge"] != JUDGE_VERSION or calibration["rubrics"] != RUBRIC_VERSION
                or calibration["driver"] != driver_pin()):
            raise ValueError("founder calibration did not qualify the pinned judge")
        coverage = calibration.get("rubric_coverage", {})
        for rubric_id, content_hash in required_rubrics(collection.cases).items():
            entry = coverage.get(rubric_id, {})
            if entry.get("qualified") is not True or entry.get("sha256") != content_hash:
                raise ValueError(f"promotion rubric {rubric_id} lacks matching qualification")
        other_lineages = {case.lineage for case in load_collection(DEV).cases} | set(calibration["lineages"])
        if other_lineages & {case.lineage for case in collection.cases}:
            raise ValueError("holdout lineage overlaps development or calibration")
    if plan.assisted_agreement_plan_sha256:
        return require_assisted_agreement(plan, collection, args.agreement_report)


@contextmanager
def checkouts(plan):
    with tempfile.TemporaryDirectory(prefix="tbd-29-reference-") as temporary:
        opened = {}
        staged = []
        try:
            for arm in (plan.reference, plan.candidate):
                if arm.revision in opened:
                    continue
                if git("rev-parse", arm.revision + "^{commit}") != arm.revision:
                    raise ValueError("expected an exact commit pin")
                if arm.revision == git("rev-parse", "HEAD"):
                    if git("status", "--porcelain", "--untracked-files=all"):
                        raise ValueError("the active eval checkout must be clean")
                    opened[arm.revision] = ROOT
                else:
                    target = Path(temporary) / arm.revision[:12]
                    git("worktree", "add", "--detach", str(target), arm.revision)
                    staged.append(target)
                    opened[arm.revision] = target
            yield opened
        finally:
            for target in reversed(staged):
                git("worktree", "remove", str(target))


def subprocess_env(paid):
    # No ambient deployment database URL, provider key, or profile is passed to either worker.
    allowed = {"PATH", "HOME", "USER", "TMPDIR", "LANG", "LC_ALL", "SSL_CERT_FILE", "SSL_CERT_DIR"}
    env = {key: value for key, value in os.environ.items() if key in allowed}
    if paid:
        env["TBD_EVAL_OPENAI_API_KEY"] = os.environ["TBD_EVAL_OPENAI_API_KEY"]
        env["TBD_EVAL_APPROVAL"] = paid.approval
    return env


def child(path, command, env, log, timeout):
    with log.open("a", encoding="utf-8") as stream:
        return subprocess.run(
            ["uv", "--directory", str(path), "run", "--locked", *command], cwd=ROOT, env=env,
            stdout=stream, stderr=subprocess.STDOUT, timeout=timeout, check=False,
        ).returncode


def schedule(plan, collection):
    jobs = []
    for repeat in range(1, plan.repeats + 1):
        order = ("reference", "candidate") if repeat % 2 else ("candidate", "reference")
        for arm in order:
            jobs.append([
                {"trial": f"{repeat}:{arm}:{case.id}", "repeat": repeat, "arm": arm,
                 "case": case.id, "case_version": case.version, "revision": getattr(plan, arm).revision}
                for case in collection.cases
            ])
    return jobs


def preserve_terminal_fragment(output, writer):
    path = output / "outcomes.jsonl"
    if not path.exists():
        return
    with path.open("r+b") as stream:
        if stream.seek(0, os.SEEK_END) == 0:
            return
        stream.seek(-1, os.SEEK_END)
        if stream.read(1) == b"\n":
            return
        stream.seek(0)
        intact, separator, fragment = stream.read().rpartition(b"\n")
        # A newline commits the record. Preserve the original bytes before reopening the append boundary.
        with (output / f"outcomes.jsonl.{writer}.partial").open("xb") as saved:
            saved.write(fragment)
        stream.truncate(len(intact) + len(separator))


def recover_outcomes(scheduled, output, events):
    preserve_terminal_fragment(output, "recovery")
    outcomes = {row["trial"]: row for row in read_jsonl(output / "outcomes.jsonl")}
    by_trial = {}
    for event in events:
        if event.get("trial") is not None:
            by_trial.setdefault(event["trial"], []).append(event)
    for job in scheduled:
        if job["trial"] in outcomes:
            continue
        journal = by_trial.get(job["trial"], [])
        status = "invalid" if journal else "unrun"
        row = empty_row(job, status)
        row["missing"].append("missing_terminal_worker_record")
        for entry in journal:
            if entry["event"] == "step_checks":
                for key in ("hard", "misses", "missing"):
                    row[key].extend(f"{entry['step']}:{check}" for check in entry[key])
        account_for_attempts(row, journal)
        outcomes[job["trial"]] = row
        append_json(output / "outcomes.jsonl", row)
    return list(outcomes.values())


def run(plan, args):
    collection_path = (args.collection or ROOT / plan.collection).resolve()
    if sha(collection_path.read_bytes()) != plan.collection_sha256:
        raise ValueError("collection bytes differ from the frozen hash")
    collection = load_collection(collection_path)
    if plan.cases:
        distinct(plan.cases)
        available = {case.id: case for case in collection.cases}
        if set(plan.cases) - available.keys():
            raise ValueError("a requested case is missing from the collection")
        collection = collection.model_copy(update={"cases": [available[name] for name in plan.cases]})
    agreement_report_hash = validate(plan, collection, args)
    jobs = schedule(plan, collection)
    scheduled = [job for batch in jobs for job in batch]
    output = output_dir(args.output)
    batch_budgets = [
        {"agent": getattr(plan, batch[0]["arm"]).config["attempts"] * sum(len(c.steps) for c in collection.cases),
         "judge": judge_calls_per_arm(collection)} for batch in jobs
    ]
    frozen = {
        "build_base": BUILD_BASE, "design": DESIGN, "shipped": SHIPPED,
        "driver_revision": git("rev-parse", "HEAD"), "driver": driver_pin(), "runner": RUNNER_VERSION,
        "metrics": METRICS_VERSION, "rubrics": RUBRIC_VERSION,
        "judge": JUDGE_VERSION if plan.paid else plan.judge_model,
        "plan": plan.model_dump(), "collection": collection.model_dump(), "schedule": scheduled,
        "required_rubrics": required_rubrics(collection.cases),
        "scheduled_judge_windows": len(jobs) * judge_calls_per_arm(collection),
        "controlled_batch_budgets": batch_budgets if not plan.paid else None,
    }
    if agreement_report_hash is not None:
        frozen["assisted_agreement_report_sha256"] = agreement_report_hash
    write_json(output / "manifest.json", {**frozen, "manifest_sha256": digest(frozen)})
    deadline = monotonic() + plan.max_seconds
    env = subprocess_env(plan.paid)
    checks = []
    try:
        with checkouts(plan) as paths:
            if plan.purpose == "promotion":
                for command in (["ruff", "check", "."], ["python", "scripts/run_database_tests.py", "-q", "-rs"]):
                    code = child(paths[plan.candidate.revision], command, subprocess_env(None), output / "regressions.log",
                                 max(1, deadline - monotonic()))
                    checks.append({"command": command, "exit": code})
            for index, batch in enumerate(jobs):
                if monotonic() >= deadline or any(check["exit"] for check in checks):
                    break
                if driver_pin() != frozen["driver"]:
                    raise ValueError("driver changed after the manifest was frozen")
                arm = getattr(plan, batch[0]["arm"])
                if plan.paid:
                    entered = [row for row in read_jsonl(output / "attempts.jsonl") if row["event"] == "call_entered"]
                    allowance = {
                        role: getattr(plan.paid, role).calls - sum(row["role"] == role for row in entered)
                        for role in ("agent", "judge")
                    }
                else:
                    allowance = batch_budgets[index]
                assignment = output / f"worker-{index}.json"
                write_json(assignment, {"jobs": batch, "deadline": deadline, "allowance": allowance})
                with disposable_database() as url:
                    try:
                        code = child(paths[arm.revision], ["python", str(DRIVER), "_worker", str(assignment)],
                                     {**env, "TEST_DATABASE_URL": url}, output / "workers.log",
                                     max(1, deadline - monotonic() + 1))
                    finally:
                        preserve_terminal_fragment(output, f"worker-{index}")
                    if code:
                        append_json(output / "attempts.jsonl", {"event": "worker_error", "batch": index, "exit": code})
    except (OSError, subprocess.SubprocessError, ValueError, SystemExit) as error:
        append_json(output / "attempts.jsonl", {"event": "comparison_error", "error": type(error).__name__,
                                               "detail": str(error)})
    events = read_jsonl(output / "attempts.jsonl")
    outcomes = recover_outcomes(scheduled, output, events)
    fragments = sorted(path.name for path in output.glob("outcomes.jsonl.*.partial"))
    summary = summarize(plan, collection.cases, outcomes)
    if plan.purpose == "promotion" and (len(checks) != 2 or any(check["exit"] for check in checks)):
        if summary["decision"] != "reject_hard_failure":
            summary["decision"] = "incomplete"
    report = {
        **summary, "manifest_sha256": digest(frozen), "collection": collection.id,
        "collection_version": collection.version, "driver_revision": frozen["driver_revision"],
        "build_base": BUILD_BASE, "design": DESIGN, "shipped": SHIPPED,
        "reference": plan.reference.revision, "candidate": plan.candidate.revision,
        "scheduled_judge_windows": frozen["scheduled_judge_windows"],
        "outcome_fragments": fragments,
        "regressions": checks,
        "trials": [{k: v for k, v in row.items() if k != "grades"} | {
            "verdicts": {g["criterion_id"]: g["verdict"] for g in row["grades"]},
        } for row in outcomes],
    }
    if agreement_report_hash is not None:
        report["assisted_agreement_report_sha256"] = agreement_report_hash
    if (fragments or any(row["event"] == "comparison_error" for row in events)) and (
        report["decision"] != "reject_hard_failure"
    ):
        report["decision"] = "incomplete"
    write_json(output / "summary.json", report)
    print(json.dumps({"decision": report["decision"], **report["totals"], "report": str(output / "summary.json")}))
    return 0 if report["decision"] in ("tie", "reference_complete", "meets_offline_rule") else 1


def worker(assignment):
    if "TEST_DATABASE_URL" not in os.environ:
        raise ValueError("the internal worker requires the disposable launcher")
    output = assignment.parent
    frozen = read_json(output / "manifest.json")
    manifest_hash = frozen.pop("manifest_sha256")
    if manifest_hash != digest(frozen) or frozen["driver"] != driver_pin():
        raise ValueError("worker manifest or overlay differs from its frozen pin")
    config = read_json(assignment)
    plan = Plan.model_validate(frozen["plan"])
    if plan.paid:
        require_paid(plan.paid.approval, os.environ.get("TBD_EVAL_APPROVAL"))
    return run_worker(plan, Collection.model_validate(frozen["collection"]),
                      config["jobs"], output, config["deadline"], config["allowance"])


def qualification(args):
    probes = {
        "aa": ("none", None, []),
        "quality": ("quality", "recall-intro", ["recall-intro"]),
        "state": ("state", "grounded-choice", ["grounded-choice"]),
        "missing": ("missing", "grounded-choice", ["grounded-choice"]),
        "retry": ("retry", "grounded-choice", ["grounded-choice"]),
        "ungraded": ("judge_abstain", "grounded-choice", ["grounded-choice"]),
        "budget": ("none", None, ["question-observed"]),
    }
    fault, fault_case, cases = probes[args.probe]
    reference = {"revision": SHIPPED, "instructions_sha256": PILOT_HASH, "config": PILOT_CONFIG}
    return Plan.model_validate({
        "version": 2, "hypothesis": args.probe, "purpose": "qualification", "collection": str(DEV.relative_to(ROOT)),
        "collection_sha256": sha(DEV.read_bytes()), "cases": cases, "repeats": 2 if args.probe == "aa" else 1,
        "max_seconds": 1 if args.probe == "budget" else 240, "reference": reference,
        "candidate": {**reference, "fault": fault, "fault_case": fault_case},
        "rule": {"minimum_wins": 0, "maximum_losses": 0, "minimum_useful": 1,
                 "maximum_fallbacks": 0, "max_trial_ms": 30_000, "max_agent_microusd_per_useful": 0},
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    qualify = commands.add_parser("qualify", help="run one controlled instrument probe")
    qualify.add_argument("probe", choices=("aa", "quality", "state", "missing", "retry", "ungraded", "budget"))
    compare = commands.add_parser("compare", help="run a pinned two-arm manifest")
    compare.add_argument("plan", type=Path)
    compare.add_argument("--collection", type=Path)
    compare.add_argument("--calibration-report", type=Path)
    compare.add_argument("--agreement-report", type=Path)
    compare.add_argument("--authorize-paid")
    calibrate = commands.add_parser("calibrate", help="run pinned unaided calibration or AI-assisted judge agreement")
    calibrate.add_argument("plan", type=Path)
    calibrate.add_argument("--sample", type=Path, default=CALIBRATION)
    calibrate.add_argument("--labels", type=Path, required=True)
    calibrate.add_argument("--authorize-paid")
    for command in (qualify, compare, calibrate):
        command.add_argument("--output", type=Path, required=True)
    command = commands.add_parser("_worker")
    command.add_argument("assignment", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "_worker":
            return worker(args.assignment)
        if args.command == "calibrate":
            from agent_eval_calibration import calibrate_judge
            return calibrate_judge(args, args.sample, RUBRIC_VERSION, driver_pin())
        if args.command == "qualify":
            args.collection = args.calibration_report = args.authorize_paid = None
            return run(qualification(args), args)
        return run(Plan.model_validate_json(args.plan.read_bytes()), args)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        print(f"agent eval: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
