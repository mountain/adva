# Research 0121 follow-up: why the `name` shard is negative

**Result.** The original residue-4 shard contains 24 normal linear order-four
magic squares. All 24 fail the four-fresh-XOR budget. Sixteen of them already
have the required orbit size 16; the other eight have orbit size 8. The
original negative result is correct, but it cannot be read as an absence of
normal magic squares or even an absence of normal magic squares with a rich
orbit. The short-construction requirement alone excludes the entire shard.
This is an external finite audit, not a new native search-word occurrence.

## Source status

- Base: [main at 6930599](https://github.com/mountain/adva/commit/6930599aa6132cdc5ec7165e0d1c8d8d09f3dee9).
  [0121](../0121-six-crossing-hypothesis-formation-search-word.md) and
  [ADR 0031](../../adr/0031-six-crossing-hypothesis-formation-search-word.md)
  are merged. Their lower bound of four gates for four distinct non-input
  masks in the frozen grammar is a counting argument. The five historical
  witnesses and the negative residue are bounded experiments. The retained
  [fifth run](../../../programs/bootstrap-0/hypothesis-formation-5.adva)
  reports 3,360 examined, 466 four-gate candidates and zero exact closures among
  those 466; it does not report the line test for rejected candidates.
- The open drafts [#235](https://github.com/mountain/adva/pull/235),
  [#234](https://github.com/mountain/adva/pull/234) and
  [#232](https://github.com/mountain/adva/pull/232) do not supply this audit.
  The 2026-12-30 missing-archive test in #235 is left untouched.
- [0123](../0123-arithmetic-universality-and-hypothesized-truth.md) and
  [#123](https://github.com/mountain/adva/pull/123) merged the two *proposals*,
  not arithmetic universality or hypothesized arithmetic truth itself as
  established results. The 0130 bounded coverage result does not discharge
  0090 generally or license 0092 vocabulary promotion. Neither is used here.

## What the guard tests

The pre-execution [contract](contract.json) fixes the universe, order, bounds,
acceptance and fresh input. The proposed working phrase **line-support guard**
is a particular test, not a new primitive. Its inputs are a nonempty family
of specified affine two-planes in `F2^4` and the fixed binary-weight cell
encoding. It returns admissible nonzero output masks, each excluded mask
with a direction space on which it vanishes, or a malformed-domain refusal.
Rank and gate construction remain separate obligations. The original planes
are the ten row, column and diagonal index sets; the two diagonals have the
same direction space. Output-row order remains observable.

For a plane `x0 + H` of four cells, a row form `a` restricts either to a
constant (when it annihilates H) or to a bit with exactly two ones. The latter
follows by pairing each point with its translate by any direction on which
the restriction is one. Write the sum of the four integer cell values minus
34 as twice a signed sum of the weights `1,2,4,8` at the constant positions.
The largest present weight exceeds the sum of all smaller weights, so this
integer residual is zero **if and only if there are no constant positions**.
Thus membership of every row in the guard is equivalent to the requested
family of line sums, without inspecting cell values. This proof applies to
the declared planes and weights, not to non-affine index sets or arbitrary
weights. The direct value-based comparator does not use the guard.

Normality is checked by visiting all sixteen cell values. For enumeration,
an independent prefix of length k has span size `2^k`; each next admissible
row outside that span admits exactly
`product(16 - 2^i, i = k+1..3)` unrestricted suffixes.
Counting all smaller independent choices this way gives the original
zero-based ordinal, not an ordinal into the reduced family. The complete
ordinal-to-row lists agree with direct lexicographic reference enumeration,
which tests invertibility through the value table rather than prefix rank.

## Rejection evidence

In a four-gate construction of four non-input mask outputs, every gate
must create one of those outputs. Repeatedly adding any available target
preserves all opportunities since availability only grows. At a fixed point
with unbuilt targets, no successful output-only sequence can exist: its
first step outside the fixed point would require two operands already inside.
The audit retains this fixed-point obstruction for each failure, checks
all pairs in the recorded fixed point, and compares membership to an
independent four-layer fresh-gate state enumeration. State merging in that
enumeration is an existence optimization for this external availability
model alone; it does not identify histories. For positive constructions the
retained ordered gates are replayed.

| Residue | Normal magic | Also exactly four gates | Also orbit size 16 |
| ---: | ---: | ---: | ---: |
| 0 | 18 | 10 | 4 |
| 1 | 42 | 14 | 4 |
| 2 | 12 | 2 | 2 |
| 3 | 48 | 28 | 12 |
| 4 | 24 | 0 | 0 |
| 5 | 72 | 42 | 26 |

At ordinal **7630** (residue 4), rows `(6,11,7,14)` give
`[1,7,16,10, 14,12,3,5, 11,13,6,4, 8,2,9,15]`, with orbit size 16.
The retained gates are `2^4=6`, `1^6=7`, `6^8=14`, where `^`
means XOR, not exponentiation. No pair in the resulting availability set
XORs to the remaining output `11`. The orbit test is an external explicit
rotation/reflection/complement enumeration; the native characteristic
polynomial certificate was not regenerated. Normality here is a direct
arithmetic check, not a substitute for that certificate.

## Reuse and refusal

Keep the rows and columns and replace the ordinary diagonals by the fresh
wrap line `[1,6,11,12]`. The guard moves from
`[6,7,9,11,13,14]` to `[6,7,9,10,13,15]`. The full 216-entry
reuse result agrees with the direct line checker. The first fresh-only
ordinal is **7244**, rows `(6,7,9,10)`; its new line sums to 34
and its two original diagonals sum to 18 and 50. Thus simply reusing the
old mask set would lose this witness. A non-affine line `[0,1,2,4]`
is refused, not assigned a false arithmetic judgment; the identity
tuple has first-line residual `-24`. Expanded values can be recomputed
from the ordered masks and the exact contract.

## Replay, measured cost, and limits

From this directory, using Bash and Python 3.12:

```sh
adva_replay=$(mktemp)
(ulimit -v 262144 && ulimit -f 128 && timeout 20s python3 audit.py) > "$adva_replay" &&
  cmp evidence.json "$adva_replay"
```

[Evidence](evidence.json) retains all output rows, their ordinals, their gate
traces and unbuilt outputs, the reuse list, guard exclusions and counts.
It is 29,550 bytes (SHA-256
`d6192451335cae2808dd7c8a289745f180e9bd30349157f747d11949b38698ba`).
Runtime measurements go to stderr and are excluded from deterministic output.

On Linux x86_64, Python 3.12.16, the corrected attempt used 51,326 counted
nodes and 0.901 s shell wall time, with 9,472 KiB process peak RSS.
For the **two identical requested line families** the reference scan shared
one 32,760-tuple direct pass (852.528 ms). The guard worked with
1,740 row attempts and 4,452 rank nodes across both passes (2.186 ms combined);
formation took 0.099 ms for primary and 0.086 ms for reuse. For context, the
four-gate oracle took 1.516 ms, witness construction 2.840 ms, verification
9.276 ms, negative controls 0.099 ms and JSON encoding 0.412 ms.
The same capped process runs both ways, including the listed verification.
These are operation counts by named kind and single-process Python timings,
not equal-cost nodes, a portable speedup or an ablation against native Rust
0121. Human reasoning and coding time were not instrumented separately;
peak memory per phase and filesystem write time were not measured.

The first attempt ran to output encoding, then failed after 0.946 s: the timing
wrapper omitted keyword forwarding. It emitted no evidence or measurement
JSON. One correction only forwarded keywords; the contract, enumerators and
checks were unchanged. Combined shell wall time for the two attempts was
1.847 s; the first attempt's budget counters are not independently retained.
No Rust/CI replay was run for this external audit.

The result is useful when Mingli, Jiamin or a later tool wants to specify
which part of “find a short construction” to relax: the value target,
the circuit budget, or a symmetry requirement. No real-task acceptance or
social trust follows. The narrow next test is to admit **one** auxiliary mask
for ordinal 7630 and independently verify a length-five trace before
asserting optimality at five for that instance. No finite witness here
constructs an M6 filler, erases occurrence or history, or proves universality.
Here additive zero is integer line-sum equality. No quotient or unit
normalization is used, including at zero; noncommutative order is untouched.

Research and implementation authored by Codex (OpenAI). Submitted through
Mingli Yuan's GitHub account as an authorized proxy. Account use is not
authorship, endorsement, or independent review by Mingli.
