"""External finite XOR continuation experiment. No native certificate authority."""

from collections import Counter, deque
from itertools import combinations
import json
from pathlib import Path
import resource
import sys
from time import perf_counter_ns

MAX_NODES = 50_000
nodes = Counter()
elapsed = {}


def require(condition, problem):
    if not condition:
        raise ValueError(problem)


def count(kind):
    if nodes.total() >= MAX_NODES:
        raise RuntimeError("Unknown/NodeBudget")
    nodes[kind] += 1


def timed(label, fn, *args):
    start = perf_counter_ns()
    result = fn(*args)
    elapsed[label] = perf_counter_ns() - start
    return result


def evaluate(mask, x):
    return sum((x >> bit) & (mask >> bit) & 1 for bit in range(4)) % 2


def replay(inputs, gates, kind):
    values = {m: tuple(evaluate(m, x) for x in range(16)) for m in inputs}
    for a, b, m in gates:
        count(kind)
        require(a < b and a in values and b in values, "operands not available")
        require(0 < m < 16 and m not in values, "not a fresh output")
        y = tuple((u + v) % 2 for u, v in zip(values[a], values[b]))
        require(y == tuple(evaluate(m, x) for x in range(16)), "wrong gate value")
        values[m] = y
    return frozenset(values)


def bind_prefix(inputs, fixture, tag):
    target = frozenset(fixture["target"])
    prefix = tuple(tuple(g) for g in fixture["prefix"])
    require(len(target) == len(fixture["target"]) == 4 and not (inputs & target),
            "target grammar")
    require(len(prefix) == 3 and all(m in target for _, _, m in prefix),
            "prefix grammar")
    available = replay(inputs, prefix, tag + ".prefix_replay")
    residual = target - available
    require(sorted(residual) == fixture["four_gate_residual"] and len(residual) == 1,
            "prefix residual")
    for a, b in combinations(sorted(available), 2):
        count(tag + ".four_gate_fixedpoint_pair")
        require(a ^ b not in residual, "prefix not target-saturated")
    return target, prefix, available, next(iter(residual))


def pairs(available, output, tag):
    result = []
    for a, b in combinations(sorted(available), 2):
        count(tag)
        if a ^ b == output:
            result.append((a, b))
    return result


def continue_with_one(available, missing, tag):
    result = {}
    for aux in range(1, 16):
        if aux == missing or aux in available:
            continue
        count(tag + ".suffix_candidate")
        p = pairs(available, aux, tag + ".suffix_pair")
        q = pairs(available | {aux}, missing, tag + ".suffix_pair") if p else []
        result[aux] = {
            "auxiliary_operand_pairs": p,
            "missing_operand_pairs": q,
            "outcome": ("witness" if q else
                        "auxiliary_unreachable" if not p else "missing_unreachable"),
            "suffix": ((*p[0], aux), (*q[0], missing)) if q else None,
        }
    return result


def from_scratch(inputs, target, tag):
    # Independent comparator: explore every reachable availability state at
    # depth <= 5 with <= 1 non-target; prefixes and residuals are not inputs.
    pending = deque([(inputs, ())])
    seen = {inputs}
    found = {}
    while pending:
        state, trace = pending.popleft()
        count(tag + ".baseline_state")
        if target <= state and len(trace) == 5:
            aux, = state - inputs - target
            found[aux] = trace
        if len(trace) == 5:
            continue
        has_auxiliary = bool(state - inputs - target)
        for a, b in combinations(sorted(state), 2):
            count(tag + ".baseline_pair")
            m = a ^ b
            if m in state or (m not in target and has_auxiliary):
                continue
            next_state = state | {m}
            if next_state not in seen:
                seen.add(next_state)
                pending.append((next_state, trace + ((a, b, m),)))
    return found


def check_trace(inputs, target, trace, aux, tag):
    available = replay(inputs, trace, tag + ".verify_gate")
    require(target <= available, "missing output")
    require(len(trace) == 5 and available - target - inputs == {aux},
            "not exactly one auxiliary and five gates")


def verify(inputs, target, prefix, outcome, baseline, tag):
    witnesses = {h: e["suffix"] for h, e in outcome.items() if e["suffix"]}
    require(witnesses.keys() == baseline.keys() and bool(witnesses),
            "feasible auxiliary sets differ or no five-gate witness")
    for h, suffix in witnesses.items():
        trace = prefix + suffix
        check_trace(inputs, target, trace, h, tag)
        check_trace(inputs, target, baseline[h], h, tag)
        outcome[h]["continued_trace"] = trace
        outcome[h]["from_scratch_trace"] = baseline[h]


def close_fixture(inputs, fixture):
    tag = fixture["role"]
    target, prefix, available, missing = timed(tag + ".bind", bind_prefix,
                                               inputs, fixture, tag)
    result = timed(tag + ".continuation", continue_with_one, available, missing, tag)
    baseline = timed(tag + ".from_scratch", from_scratch, inputs, target, tag)
    timed(tag + ".verify", verify, inputs, target, prefix, result, baseline, tag)
    return {"ordinal": fixture["ordinal"], "target": fixture["target"],
            "frozen_prefix": prefix, "prefix_available": sorted(available),
            "four_gate_unbuilt": missing, "exact_minimum": 5,
            "feasible_auxiliaries": sorted(baseline), "auxiliary_results": result}


def expect_refusal(fn, message, *args):
    try:
        fn(*args)
    except ValueError as exc:
        require(str(exc) == message, "wrong refusal: " + str(exc))
        return str(exc)
    raise ValueError("negative control was accepted")


def controls(inputs, primary):
    prefix = primary["frozen_prefix"]
    h = primary["feasible_auxiliaries"][0]
    trace = primary["auxiliary_results"][h]["continued_trace"]
    return {
        "reorder": expect_refusal(replay, "operands not available", inputs,
                                  (prefix[1], prefix[0], prefix[2]), "control"),
        "drop_last": expect_refusal(check_trace, "missing output", inputs,
                                    frozenset(primary["target"]), trace[:-1], h, "control"),
    }


def serialize(result):
    return json.dumps(result, separators=(",", ":"), sort_keys=True)


def main():
    with Path(__file__).with_name("contract.json").open() as stream:
        contract = json.load(stream)
    inputs = frozenset(contract["inputs"])
    first, second = [close_fixture(inputs, fixture) for fixture in contract["fixtures"]]
    negative = timed("controls", controls, inputs, first)
    payload = {"status": "checked_finite_minima", "primary": first, "fresh_reuse": second,
               "negative_controls": negative, "nodes": dict(nodes), "total_nodes": nodes.total()}
    print(timed("serialization", serialize, payload))
    print(json.dumps({"ns": elapsed,
                      "peak_rss_kib_linux": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss},
                     sort_keys=True), file=sys.stderr)


if __name__ == "__main__":
    main()
