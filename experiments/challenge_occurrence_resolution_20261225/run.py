"""Research-only resolution of modeled challenge occurrences."""
import hashlib
import json
import resource
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / "scoped_challenge_continuation_20261224" / "evidence.json"
SCOPES = ("role-reversal", "extraction-path-drift")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verdict(scope, observation):
    left, right = observation
    if scope == SCOPES[0]:
        return "RoleOrderMatches" if (left, right) == ("reference", "native") else "WrongRoleOrder"
    if scope == SCOPES[1]:
        return "PathKeyPresent" if right in left else "MissingPathKey"
    raise ValueError("undeclared scope")


def apply_one(pending, declarations, receipt):
    target, scope, observation, answer = receipt
    if target not in pending:
        return "TargetNotPending"
    declared = declarations[target]
    if declared["scope"] != scope:
        return "ScopeMismatch"
    if declared["observation"] != observation:
        return "ObservationMismatch"
    if verdict(scope, observation) != answer:
        return "VerdictMismatch"
    pending.remove(target)
    return "Resolved"


def scope_decisions(pending, declarations):
    blocked = {declarations[name]["scope"] for name in pending}
    return {scope: "Challenged" if scope in blocked else "ConditionalReuse" for scope in SCOPES}


def run_case(case, declarations, receipts):
    opened = list(case["opens"])
    require(len(opened) == len(set(opened)) and set(opened) <= declarations.keys(), case["id"])
    pending, resolved, attempts = opened.copy(), [], []
    for name in case["submissions"]:
        receipt = receipts[name]
        reason = apply_one(pending, declarations, receipt)
        attempts.append({"receipt": name, "input": receipt, "reason": reason})
        if reason == "Resolved":
            resolved.append(receipt[0])
    return {
        "id": case["id"], "opened": opened, "attempts": attempts, "pending": pending,
        "resolved": resolved, "decisions": scope_decisions(pending, declarations),
    }


def weakened(case, declarations, receipts):
    pending = list(case["opens"])
    for name in case["submissions"]:
        _, scope, _, answer = receipts[name]
        pending = [
            item for item in pending
            if declarations[item]["scope"] != scope
            or verdict(scope, declarations[item]["observation"]) != answer
        ]
    return pending


def elapsed(start):
    return time.perf_counter_ns() - start


def main():
    begin = time.perf_counter_ns()
    contract = json.loads((HERE / "contract.json").read_bytes())
    fixture_bytes = (HERE / "fixtures.json").read_bytes()
    fixtures = json.loads(fixture_bytes)
    parent_bytes = PARENT.read_bytes()
    require(hashlib.sha256(parent_bytes).hexdigest() == contract["parent_evidence_sha256"], "parent pin")
    parent = json.loads(parent_bytes)
    require(tuple(item["scope"] for item in parent["witnesses"]) == SCOPES, "parent scope")
    cases = fixtures["cases"]
    require(len(cases) == contract["budget"]["candidate_limit"] == 10, "fixture cap")
    intake_ns = elapsed(begin)
    start = time.perf_counter_ns()
    declarations, receipts = fixtures["declarations"], fixtures["receipts"]
    # Only declared, well-typed fixtures are in scope; not an arbitrary JSON receiver.
    plan = [(case, case["id"] == "fresh-path-scope") for case in cases]
    construction_ns = elapsed(start)
    rows, primary_ns, reuse_ns, weakened_ns = [], 0, 0, 0
    for case, fresh in plan:
        start = time.perf_counter_ns()
        result = run_case(case, declarations, receipts)
        if fresh:
            reuse_ns += elapsed(start)
        else:
            primary_ns += elapsed(start)
        start = time.perf_counter_ns()
        result["scope_verdict_only_pending"] = weakened(case, declarations, receipts)
        weakened_ns += elapsed(start)
        rows.append(result)

    start = time.perf_counter_ns()
    for case, row in zip(cases, rows, strict=True):
        require([a["reason"] for a in row["attempts"]] == case["results"], case["id"])
        require(row["pending"] == case["pending"] and row["resolved"] == case["resolved"], case["id"])
        require(row["opened"] == case["opens"], case["id"])
        require(all(row["decisions"][scope] == (
            "Challenged" if any(declarations[p]["scope"] == scope for p in case["pending"])
            else "ConditionalReuse"
        ) for scope in SCOPES), case["id"])
    false_clearances = [
        {"id": row["id"], "occurrences": [p for p in row["pending"] if p not in row["scope_verdict_only_pending"]]}
        for row in rows if set(row["pending"]) - set(row["scope_verdict_only_pending"])
    ]
    require(false_clearances == [
        {"id": "parallel-same-scope", "occurrences": ["R2"]},
        {"id": "retargeted-observation", "occurrences": ["R1", "R2"]},
        {"id": "no-open-target", "occurrences": ["R1"]},
    ], "baseline separation")
    require(PARENT.read_bytes() == parent_bytes, "parent changed")
    validation_ns = elapsed(start)

    outcome = {
        "status": "PassedFiniteChallengeOccurrenceResolution",
        "parent_sha256": contract["parent_evidence_sha256"],
        "fixtures_sha256": hashlib.sha256(fixture_bytes).hexdigest(),
        "false_clearances": false_clearances, "cases": rows,
        "authority": "ResearchLocalOnly", "launch_authorized": False,
    }
    start = time.perf_counter_ns()
    data = (json.dumps(outcome, indent=2, sort_keys=True) + "\n").encode()
    serialization_ns = elapsed(start)
    print(json.dumps({
        "input_validation_ns": intake_ns, "construction_ns": construction_ns,
        "primary_evaluation_ns": primary_ns, "fresh_reuse_ns": reuse_ns,
        "weakened_evaluation_ns": weakened_ns, "verification_ns": validation_ns,
        "serialization_ns": serialization_ns, "total_before_output_ns": elapsed(begin),
        "rss_kib_process_linux": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "decisions": len(rows), "search_candidates": 0, "correction_replays": 0,
        "evidence_bytes": len(data), "evidence_sha256": hashlib.sha256(data).hexdigest(),
    }, sort_keys=True), file=sys.stderr)
    sys.stdout.buffer.write(data)


if __name__ == "__main__":
    main()
