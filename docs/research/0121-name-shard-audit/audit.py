"""External arithmetic reference, not a native Adva checker."""

from collections import Counter
from itertools import combinations, permutations
import json
from pathlib import Path
import resource
import sys
from time import perf_counter_ns


INPUTS = frozenset((1, 2, 4, 8))
MASKS = tuple(range(1, 16))
CAP = 80_000
nodes = Counter()
ns = {}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def visit(stage):
    if nodes.total() >= CAP:
        raise RuntimeError("Unknown: node budget reached")
    nodes[stage] += 1


def timed(label, fn, *args, **kwargs):
    then = perf_counter_ns()
    value = fn(*args, **kwargs)
    ns[label] = perf_counter_ns() - then
    return value


def table(rows):
    return tuple(1 + sum(
        2**j * (sum(((x >> i) & (a >> i) & 1) for i in range(4)) % 2)
        for j, a in enumerate(rows)) for x in range(16))


def direct(lines_a, lines_b, circuits):
    first, second = {}, {}
    ordinal = 0
    four = [0] * 6
    for rows in permutations(MASKS, 4):
        visit("direct_tuple")
        cells = table(rows)
        if len(set(cells)) != 16:
            continue
        four[ordinal % 6] += frozenset(rows) in circuits
        if all(sum(cells[x] for x in line) == 34 for line in lines_a):
            first[ordinal] = rows
        if all(sum(cells[x] for x in line) == 34 for line in lines_b):
            second[ordinal] = rows
        ordinal += 1
    return first, second, ordinal, four


def line_guard(lines):
    need(bool(lines), "empty line family")
    directions = set()
    for line in lines:
        need(len(line) == 4 and len(set(line)) == 4 and
             all(type(x) is int and 0 <= x < 16 for x in line),
             "not four distinct four-bit cells")
        direction = frozenset(x ^ line[0] for x in line)
        need(all(a ^ b in direction for a, b in combinations(direction, 2)),
             "not an affine two-plane")
        directions.add(tuple(sorted(direction)))
    excluded_by = {
        m: [list(h) for h in sorted(directions)
            if all((m & d).bit_count() % 2 == 0 for d in h)]
        for m in MASKS
    }
    return {
        "allowed_masks": [m for m in MASKS if not excluded_by[m]],
        "excluded_by": {m: h for m, h in excluded_by.items() if h},
        "direction_spaces": sorted(directions),
    }


def generated(guard, stage):
    result = {}

    def extend(rows, span, rank):
        k = len(rows)
        if k == 4:
            need(rank not in result, "rank collision")
            result[rank] = rows
            return
        # For a choice at prefix length k, the remaining suffix has
        # product(16 - 2**i for i in range(k+1,4)) completions.
        completions = (14 * 12 * 8, 12 * 8, 8, 1)
        for m in guard["allowed_masks"]:
            visit(stage + "_row")
            if m not in span:
                below = m - 1
                for s in span:
                    visit(stage + "_rank")
                    below -= 0 < s < m
                extend(rows + (m,), span | {s ^ m for s in span},
                       rank + below * completions[k])

    extend((), {0}, 0)
    return result


def four_gate_table():
    # Audit oracle: all fresh-XOR state sets at exactly depth four.
    states = {INPUTS}
    sizes = [1]
    for _ in range(4):
        next_states = set()
        for avail in states:
            for a, b in combinations(sorted(avail), 2):
                visit("gate_layer_pair")
                m = a ^ b
                if m not in avail:
                    next_states.add(avail | {m})
        states = next_states
        sizes.append(len(states))
    return {s - INPUTS for s in states}, sizes


def construct(rows):
    target = set(rows)
    need(not target & INPUTS, "four-new-output premise missing")
    avail = set(INPUTS)
    gates = []
    # A deterministic positive trace or a fixed-point obstruction.
    while target - avail:
        gate = None
        for a, b in combinations(sorted(avail), 2):
            visit("construct_pair")
            if (a ^ b) in target - avail:
                gate = (a, b, a ^ b)
                break
        if gate is None:
            break
        gates.append(gate)
        avail.add(gate[-1])
    return gates, sorted(target - avail)


def orbit_size(cells):
    def rotate(c):
        return tuple(c[4 * (3 - j) + i] for i in range(4) for j in range(4))

    d4 = set()
    for _ in range(4):
        d4.add(cells)
        d4.add(tuple(cells[4 * i + 3 - j] for i in range(4) for j in range(4)))
        cells = rotate(cells)
    return len(d4 | {tuple(17 - v for v in c) for c in d4})


def classify(primary):
    result = []
    for n, rows in primary.items():
        gates, residual = construct(rows)
        result.append({"ordinal": n, "rows": rows, "gates": gates,
                       "unbuilt_outputs": residual})
    return result


def verify(entries, lines, circuits):
    counts = [[0, 0, 0] for _ in range(6)]
    for e in entries:
        rows = e["rows"]
        visit("verification_tuple")
        cells = table(rows)
        need(set(cells) == set(range(1, 17)) and
             all(sum(cells[x] for x in line) == 34 for line in lines), "line witness")
        available = set(INPUTS)
        for a, b, m in e["gates"]:
            visit("verify_pair")
            need(a < b and {a, b} <= available and m not in available
                 and m in rows and m == a ^ b, "gate replay")
            available.add(m)
        residual = set(rows) - available
        need(sorted(residual) == e["unbuilt_outputs"], "wrong residual")
        if residual:
            for a, b in combinations(sorted(available), 2):
                visit("verify_pair")
                need(a ^ b not in residual, "not saturated")
        need((not residual) == (frozenset(rows) in circuits), "gate layer disagrees")
        e["orbit_size"] = orbit_size(cells)
        shard = e["ordinal"] % 6
        counts[shard][0] += 1
        counts[shard][1] += not residual
        counts[shard][2] += not residual and e["orbit_size"] == 16
    return counts


def controls(lines):
    visit("controls")
    try:
        line_guard([[0, 1, 2, 4]])
    except ValueError as exc:
        need(str(exc) == "not an affine two-plane", "incorrect refusal")
    else:
        raise ValueError("nonaffine line accepted")
    visit("controls")
    identity = table((1, 2, 4, 8))
    residual = sum(identity[x] for x in lines[0]) - 34
    need(residual != 0 and 1 not in line_guard(lines)["allowed_masks"],
         "incorrect arithmetic rejection")
    return {"nonaffine": "refused", "identity_first_line_residual": residual}


def main():
    spec = json.loads(Path(__file__).with_name("contract.json").read_text())
    lines = spec["primary_lines"]
    fresh_lines = lines[:8] + [[1, 6, 11, 12]]
    circuits, levels = timed("gate_oracle", four_gate_table)
    baseline, baseline_reuse, total, four = timed("direct_both", direct,
                                                  lines, fresh_lines, circuits)
    guard = timed("primary_guard_formation", line_guard, lines)
    primary = timed("guard_primary_generation", generated, guard, "primary")
    new_guard = timed("reuse_guard_formation", line_guard, fresh_lines)
    fresh = timed("guard_reuse_generation", generated, new_guard, "reuse")
    need(total == 20_160 and four[4] == 466, "original ordinal/count calibration")
    need(primary == baseline and fresh == baseline_reuse, "direct list mismatch")
    need(bool(fresh.keys() - primary.keys()), "no fresh positive instance")
    entries = timed("construction", classify, primary)
    counts = timed("verification", verify, entries, lines, circuits)
    need(counts[4][1] == 0, "original negative shard mismatch")
    control = timed("controls", controls, lines)
    data = {
        "outcome": "complete",
        "unique_independent_tuples": total,
        "four_gate_only_counts": four,
        "four_gate_oracle_layer_sizes": levels,
        "shard_count_columns": ["normal_magic", "also_four_gates", "also_orbit_16"],
        "shard_counts": counts,
        "primary_guard": guard,
        "primary": entries,
        "reuse_guard": new_guard,
        "reuse": [[n, rows] for n, rows in fresh.items()],
        "first_reuse_only": min(fresh.keys() - primary.keys()),
        "negative_controls": control,
        "nodes": dict(nodes),
        "total_nodes": nodes.total(),
    }
    encoded = timed("json_serialization", json.dumps, data, separators=(",", ":"))
    print(encoded)
    print(json.dumps({"ns": ns, "peak_rss_kib_linux": resource.getrusage(
        resource.RUSAGE_SELF).ru_maxrss}, sort_keys=True), file=sys.stderr)


if __name__ == "__main__":
    main()
