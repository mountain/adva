# Complete coverage does not imply compatible overlap

Bounded external evidence for a local gluing obligation linking 0090 and 0118.
No new proposed word, native Close, or change to the claims registry.

## Question and exact scope

If two pieces together observe every coordinate, can their local Boolean
observations be closed into one object? The [frozen contract](contract.json)
declares two windows in a fixed-depth binary leaf universe. A sign is an
assumed correct local requirement for the prospective joint assignment;
two such requirements can conflict. A missing mark makes no assertion,
and nothing in this experiment treats a timeout as negative evidence.
We exhaust the 729 ordered pairs of three-entry depth-two tables, and
reuse the checker on three declared depth-three cases. This does not rerun
the already merged 0130 coverage or 0204 timeout experiments. It applies
the 0118 locality caution to restriction/gluing of leaf assignments, not
to the original polynomial transport model.

## Exact criterion

At a covered leaf, each local sign must equal the global value there.
Opposite signs at any shared leaf therefore give zero completions. If
there is no disagreement, the union of signed requirements assigns every
covered leaf consistently. Each of the remaining leaves is then an
independent Boolean choice: with k missing leaves, there are exactly
2^k completions. Thus uniqueness requires both complete coverage and
overlap agreement, under precisely the independent Boolean model. This
argument does not infer a semantic contradiction outside that model.

For windows (00,01,10) and (01,10,11), compare left `+-+` paired with
right `-++` or `+-+`. Both pairs cover the universe, and each side in
each pair has two positives. The former has one completion; the latter
disagrees at 01 and 10 and has none. So equality of local cardinalities
cannot repair disagreement of the actual signed observations.

The direct rule agreed with independent assignment enumeration on all
732 inputs. Coverage-only closure made 112 false closes among the 729
primary inputs. At depth three the fresh examples produce, in order:
unique, incompatible, and compatible but incomplete. The incompatible
case retains both signs at the disputed leaf; the incomplete case retains
missing leaf 111. The checker does not treat these as the same refusal.
These are finite counterexamples to a deliberate baseline, not a bug
report against Adva or an assertion about arbitrary gluing.

## Replay and costs

From repository root, with standard-library Python on Linux:

```sh
timeout 30s python3 experiments/prefix_overlap_gluing_20261228/run.py > /tmp/adva-prefix-overlap.json
cmp /tmp/adva-prefix-overlap.json experiments/prefix_overlap_gluing_20261228/evidence.json
```

[Evidence](evidence.json) retains each exact input, residual and oracle count.
[Costs](cost.json) record one route, 13,164 counted input/completion nodes,
zero corrections and per-process peak RSS. Output writing, authoring,
network and persistence are not timed. The file length is not memory.

## Status and next handoff

As of 2026-12-28 main was `6930599aa6132cdc5ec7165e0d1c8d8d09f3dee9`.
#232, #234 and #235 were open. All eight workflows on the previous #235
head `3b600c8ea4f0f4e1744f2156cd73612ea02fdd88` passed. 0130 and 0204
are merged finite experiments; today's gluing check remains unmerged.
The proof above is only for independent Boolean leaves, not a proof of
arithmetic universality. Both 0123 words remain Proposed, 0090 remains
incomplete, and the 0092 all-fillings and promotion target is untouched.
The arithmetic write-up neither changes additive zero or multiplicative
unit nor asserts invertibility, order erasure, or an M6 filler.

For Mingli and later agents, the handoff can request the conflicting leaf
and both signed requirements instead of more coverage. For Jiamin this is
a possible way to compare two reviewed portions of a common table; practical
use is unmeasured. The smallest useful next check is one actual 0118
transport with two local pieces and a declared shared coordinate, to see
whether the transport receipts already preserve the data this diagnostic
needs. Do not substitute more synthetic leaf enumerations for that check.

Project-original under Unknown v0.3. Authored by Codex (OpenAI), submitted
through Mingli Yuan's authorized account proxy, not his review or endorsement.
