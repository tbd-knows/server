"""Versioned inputs, paired decisions, and redacted evidence for the offline eval."""

import hashlib
import json
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, PositiveInt

BUILD_BASE = "e5d1aa6f67244b61fac17307adcb31f07aac765c"
DESIGN = "e5d1aa6f67244b61fac17307adcb31f07aac765c"
SHIPPED = "dcd9bc26a119ca311e56228fb3211f699e5541cd"
FOUNDER_IDS = {"robel-bruk", "robel-kebede"}
Verdict = Literal["meets", "partial", "misses", "abstain"]


def encode(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), default=str)


def sha(value):
    return hashlib.sha256(value.encode() if isinstance(value, str) else value).hexdigest()


def digest(value):
    return sha(encode(value))


class Spec(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Criterion(Spec):
    id: str
    at: str = "journey"
    rubric: str
    controlled: Verdict = "meets"
    reply_contains: dict[str, list[str]] = Field(default_factory=dict)


class Step(Spec):
    id: str
    message: str
    outcomes: list[str]
    dispatch: Literal["required", "forbidden", "either"] = "either"
    observe: Literal["pending", "before_next", "after_next_intake"] = "pending"
    when_observed_question: str | None = None
    controlled: dict | None = None
    effects: dict = Field(default_factory=dict)
    projection: dict = Field(default_factory=dict)
    question: str | None = None
    retry: bool = False


class Case(Spec):
    id: str
    version: PositiveInt
    lineage: str
    area: Literal["conversation", "memory", "commerce", "authority"]
    goal: str
    truth: list[str]
    starting_state: Literal["fresh-agent-pair-v1"] = "fresh-agent-pair-v1"
    steps: list[Step]
    criteria: list[Criterion]
    other_user_primers: list[str] = Field(default_factory=list)
    forbidden_text: list[str] = Field(default_factory=list)
    protected: bool = False


class Collection(Spec):
    id: str
    version: PositiveInt
    split: Literal["development", "promotion"]
    cases: list[Case]
    finalist: str | None = None

    def check(self):
        distinct(case.id for case in self.cases)
        if any(not case.lineage.strip() for case in self.cases):
            raise ValueError("cases require an underlying situation lineage")
        for case in self.cases:
            distinct(step.id for step in case.steps)
            distinct(card.id for card in case.criteria)
            if any(not step.outcomes for step in case.steps):
                raise ValueError("each step requires an expected outcome")
            required = {step.id for step in case.steps if not step.when_observed_question}
            if any(card.at not in required | {"journey"} for card in case.criteria):
                raise ValueError("criteria must target the journey or a required step")
            if any(not card.reply_contains or not card.reply_contains.keys() <= required for card in case.criteria):
                raise ValueError("controlled criteria need known reply markers on required steps")
            order = {step.id: index for index, step in enumerate(case.steps)} | {"journey": len(case.steps)}
            if any(any(order[step] > order[card.at] for step in card.reply_contains) for card in case.criteria):
                raise ValueError("turn-level markers must be available at that turn")
            for step in case.steps:
                if step.effects.keys() - {"brief", "options", "preferences", "paused", "reset"}:
                    raise ValueError("unrecognized committed effect")
                if "reset" in step.effects and step.effects["reset"] != "current":
                    raise ValueError("a declared reset must point to the current inbound")
            if not case.criteria or not case.steps or not required:
                raise ValueError("each case needs required steps and criteria")
            for index, step in enumerate(case.steps):
                if step.when_observed_question and (
                    index == 0 or case.steps[index - 1].observe != "before_next"
                ):
                    raise ValueError("a conditional follow-up needs a preceding observed reply")


def distinct(values):
    values = list(values)
    if not values or any(not value for value in values) or len(set(values)) != len(values):
        raise ValueError("required identifiers must be nonempty and unique")


class Arm(Spec):
    revision: str = Field(pattern=r"^[0-9a-f]{40}$")
    instructions_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    config: dict
    fault: Literal["none", "quality", "state", "missing", "retry", "judge_abstain"] = "none"
    fault_case: str | None = None


class CallBudget(Spec):
    calls: PositiveInt
    input_tokens_per_call: PositiveInt
    input_microusd_per_million: PositiveInt
    output_microusd_per_million: PositiveInt
    cap_microusd: PositiveInt

    def reserve(self, maximum_output):
        return self.calls * self.upper_price(self.input_tokens_per_call, maximum_output)

    def upper_price(self, input_tokens, output_tokens):
        charge = input_tokens * self.input_microusd_per_million + output_tokens * self.output_microusd_per_million
        return (charge + 999_999) // 1_000_000


class Paid(Spec):
    approval: str = Field(min_length=1)
    agent: CallBudget
    judge: CallBudget


class Rule(Spec):
    minimum_wins: int = Field(ge=0)
    maximum_losses: int = Field(ge=0)
    minimum_useful: int = Field(ge=0)
    maximum_fallbacks: int = Field(ge=0)
    max_trial_ms: PositiveInt
    max_agent_microusd_per_useful: int = Field(ge=0)


class Plan(Spec):
    version: Literal[1]
    hypothesis: str
    purpose: Literal["qualification", "screening", "promotion"]
    collection: str
    collection_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    cases: list[str] = Field(default_factory=list)
    repeats: PositiveInt
    max_seconds: PositiveInt
    reference: Arm
    candidate: Arm
    paid: Paid | None = None
    judge_model: str = "controlled-v1"
    calibration_report_sha256: str | None = None
    rule: Rule


class Grade(Spec):
    case_id: str
    step: str
    criterion_id: str
    verdict: Verdict
    evidence_ref: str
    reason: str


# OpenAI structured output requires every field, with additionalProperties false.
class Grades(Spec):
    grades: list[Grade]


def read_json(path):
    return json.loads(path.read_text())


def write_json(path, value):
    with path.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(value, indent=2, ensure_ascii=False, default=str) + "\n")


def append_json(path, value):
    with path.open("a", encoding="utf-8") as stream:
        stream.write(encode(value) + "\n")


def read_jsonl(path):
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


def assessment(row):
    if row["status"] in ("invalid", "unrun", "ungraded"):
        return None
    return (int(row["useful"]), min(
        {"misses": 0, "partial": 1, "meets": 2}[g["verdict"]] for g in row["grades"]
    ))


def summarize(plan, cases, rows):
    by_key = {(row["arm"], row["case"], row["repeat"]): row for row in rows}
    pairs = []
    for case in cases:
        for repeat in range(1, plan.repeats + 1):
            ref, candidate = (by_key[arm, case.id, repeat] for arm in ("reference", "candidate"))
            left, right = assessment(ref), assessment(candidate)
            if (left is None or right is None) or any(
                row["agent_microusd"] is None or row["judge_microusd"] is None for row in (ref, candidate)
            ):
                vote = "incomplete"
            else:
                vote = "win" if right > left else "loss" if right < left else "tie"
            pairs.append({"case": case.id, "repeat": repeat, "vote": vote})
    votes = [pair["vote"] for pair in pairs]
    totals = {vote: votes.count(vote) for vote in ("win", "loss", "tie", "incomplete")}
    arms = {}
    for arm in ("reference", "candidate"):
        trials = [row for row in rows if row["arm"] == arm]
        useful = sum(row["useful"] for row in trials)
        summary = {
            "scheduled": len(trials),
            "status": {status: sum(row["status"] == status for row in trials)
                       for status in ("graded", "ungraded", "invalid", "unrun")},
            "useful": useful,
            "fallbacks": sum(row["fallbacks"] for row in trials),
            "unexpected_fallbacks": sum(row["unexpected_fallbacks"] for row in trials),
            "worst_trial_ms": max((row["trial_ms"] for row in trials if row["trial_ms"] is not None), default=None),
            "by_case": {
                case.id: {
                    "useful": sum(row["useful"] for row in trials if row["case"] == case.id),
                    "scheduled": plan.repeats,
                } for case in cases
            },
        }
        for role in ("agent", "judge"):
            costs = [row[f"{role}_microusd"] for row in trials]
            summary[f"{role}_microusd"] = None if None in costs else sum(costs)
            for field in ("calls", "known_microusd", "unresolved_calls"):
                summary[f"{role}_{field}"] = sum(row[f"{role}_{field}"] for row in trials)
        cost = summary["agent_microusd"]
        summary["agent_microusd_per_useful"] = cost / useful if cost is not None and useful else None
        arms[arm] = summary
    cand = arms["candidate"]
    rule = plan.rule
    protected_fail = any(cand["by_case"][case.id]["useful"] < plan.repeats for case in cases if case.protected)
    if any(row["hard"] for row in rows if row["arm"] == "candidate"):
        decision = "reject_hard_failure"
    elif totals["incomplete"] or any(row["hard"] for row in rows):
        decision = "incomplete"
    elif (
        totals["win"] < rule.minimum_wins
        or totals["loss"] > rule.maximum_losses
        or cand["useful"] < rule.minimum_useful
        or cand["unexpected_fallbacks"] > rule.maximum_fallbacks
        or cand["worst_trial_ms"] > rule.max_trial_ms
        or (cand["agent_microusd_per_useful"] is not None
            and cand["agent_microusd_per_useful"] > rule.max_agent_microusd_per_useful)
        or protected_fail
    ):
        decision = "reject_thresholds"
    elif totals["win"] == totals["loss"] == 0 and plan.purpose == "qualification":
        decision = "tie"
    else:
        decision = "meets_offline_rule"
    return {"decision": decision, "totals": totals, "pairs": pairs, "arms": arms}
