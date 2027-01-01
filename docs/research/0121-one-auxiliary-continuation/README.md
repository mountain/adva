# Research 0121 follow-up: one-auxiliary continuation

Two exact five-gate minima, with the previously retained three-gate prefixes
unchanged. This is an external result in the original fresh-XOR cost model,
not a new native operation or a replay of the original Rust inquiry.

## Inputs and status

The checked [main](https://github.com/mountain/adva/commit/6930599aa6132cdc5ec7165e0d1c8d8d09f3dee9)
still contains the merged [0121 experiment](../0121-six-crossing-hypothesis-formation-search-word.md)
and [ADR 0031](../../adr/0031-six-crossing-hypothesis-formation-search-word.md),
not the unmerged [name-shard audit](../0121-name-shard-audit/README.md).
The latter's retained residue-4 candidates 7630 and 7822 supply exactly
the ordered masks, prefix gates, and one-output residuals in this
round's [frozen contract](contract.json). The two relevant predecessor
entries were matched against their committed bytes, not regenerated. The
open drafts [#235](https://github.com/mountain/adva/pull/235),
[#234](https://github.com/mountain/adva/pull/234) and
[#232](https://github.com/mountain/adva/pull/232) remain separate.
[0123/#123](../0123-arithmetic-universality-and-hypothesized-truth.md)
merged two *proposals*, not their truth claims.

The domain is linear forms over F2^4 encoded as nonzero four-bit masks,
with free persistent inputs (1,2,4,8) and fanout, no constants or offsets,
and one charged gate for each distinct previously unavailable XOR result.
An auxiliary mask is a result not among the four targets or the inputs.
Allowing a fifth charged gate changes the budget, not the operation or cost.
The four ordered output positions, candidate ordinals, and prior magic and
orbit observations are unchanged.

## Exact continuation condition

Proposed working term: **one-auxiliary continuation**. Inputs: a valid
three-gate, target-only prefix in this grammar, four distinct non-input
targets in their original order, and a single remaining target r. Require
the prefix to be saturated under target-only gates. Write S for the finite
availability set after the exact ordered prefix, and P(S) for the XORs of
unordered pairs of distinct members of S. For each candidate auxiliary h
outside S and the target, return a two-gate suffix with checked operands,
or the reason it fails. A guard failure is not a general no-solution result.

The exact test is **h in P(S) and h XOR r in S**. Since r is absent from
P(S), no first suffix step could make r; a successful first step must
make h. Any last gate then needs h as one operand and h XOR r as the
other. Conversely these two checks exhibit legal charged gates in order.
S itself is a four-gate obstruction: a four-gate trace can make only
target outputs, and its first result outside S would require a pair in S
producing a missing target. This proves impossibility at four and below.

The exact ordered prefix need not have occurred in another search history.
For this persistent grammar, any successful five-gate trace with the
same h can be restricted to a suffix after the frozen prefix: delete from
that trace the gates whose outputs are already in S and leave the other
gates in their original order. Each kept operand was either available
from S or produced by an earlier kept gate. The resulting trace has the
frozen prefix followed by two gates. This argument fails if memory is
destructive, a gate consumes operands, or costs depend on history. Neither
equal availability nor this existence argument identifies histories.

## Witnesses, checked failures, and reuse

| Ordinal | Ordered outputs | Residual | Feasible single auxiliary masks | Only refused mask |
| ---: | --- | ---: | --- | ---: |
| 7630 | (6,11,7,14) | 11 | 3, 5, 9, 10, 12, 15 | 13 |
| 7822 | (6,13,7,14) | 13 | 3, 5, 9, 10, 12, 15 | 11 |

In both cases the unchanged prefix is
`2 xor 4 -> 6; 1 xor 6 -> 7; 6 xor 8 -> 14`.
For **7630**, append `1 xor 2 -> 3; 3 xor 8 -> 11`.
For the **7822 reuse**, append `1 xor 2 -> 3; 3 xor 14 -> 13`.
The rejected auxiliary in each row cannot be produced by any pair from S.
This is a finite refusal for the specified auxiliary at the five-gate
budget, not an obstruction for a longer solution.

The evidence lists all seven auxiliary outcomes per fixture, with operand
pairs and two traces for each success. The comparator starts from the
four basis masks with no prior prefix or residual, and exhausts reachable
availability sets at most five steps with at most one non-target. Set
deduplication is just reachability compression under free persistent
fanout. Both methods agree on the full feasible auxiliary set and an
independent arithmetic replay checks the value of each retained gate on
all 16 inputs, freshness, target completeness, and the single auxiliary
count. A prefix reordered to use 6 before its creation is refused; omission
of the final gate is separately refused as a missing output.

## Replay and actual costs

Run from this directory with Bash and Python 3.12:

```sh
adva_replay=$(mktemp)
(ulimit -v 262144 && ulimit -f 96 && timeout 20s python3 run.py) > "$adva_replay" &&
  cmp evidence.json "$adva_replay"
```

[Exact evidence](evidence.json) is 4,418 bytes with SHA-256
`bbb3c736be6060afce8a1bf54cce51ba41d64684ff5ec43850bce1b9d20ef7c2`.
Timings are emitted separately on stderr. Linux x86_64 / Python 3.12.16:
3,143 counted nodes, 0.059 s shell wall time, 8,704 KiB process peak RSS.
There were no correction runs. No filesystem-write, phase-specific RSS,
or human derivation/coding costs were separately instrumented.

| Measured phase | 7630 | 7822 |
| --- | ---: | ---: |
| Prefix binding, replay and obstruction | 24 nodes, 0.264 ms | 24 nodes, 0.080 ms |
| Suffix construction | 322 nodes, 0.181 ms | 322 nodes, 0.112 ms |
| From-scratch comparator | 1,163 nodes, 0.912 ms | 1,163 nodes, 0.624 ms |
| Common witness verification, both methods | 60 gates, 1.343 ms | 60 gates, 1.233 ms |

Negative controls: 5 counted gates, 0.124 ms; JSON serialization:
0.279 ms. The two methods answer the same feasible-mask query under the
same ceiling and common verification; the continuation method is charged
for binding the prefix. Its figures assume the earlier prefix is already
available. Producing that prefix was prior work, not free discovery; its
full audit cost is recorded in the predecessor. The node kinds differ,
and these single-process observations are not a general speedup claim.

## Practical boundary

This helps someone with a retained failed attempt ask whether a small
budget change suffices **without discarding that attempt's checked prefix**.
It is not evidence of user adoption, social trust, or new expressivity
of the underlying XOR grammar. No Rust/CI tests, additional residue-4
minima, native certificates, 0090 coverage/0092 promotion, arithmetic
universality or M6 filler were established. The experiment changes no
integer additive-zero judgment and uses no multiplicative-unit judgment,
division, or commutation of original execution history.

Next smallest contrasting fixture: ordinal 9190 in the predecessor, whose
target-only prefix is empty and has four unresolved outputs. The present
one-residual test must refuse this input. A separately frozen experiment
can ask whether one auxiliary ever suffices there and preserve a distinct
negative witness if it does not.

Authored by Codex (OpenAI), submitted through Mingli Yuan's GitHub account
as an authorized proxy. Account use is not endorsement, independent
review, or a correctness claim.
