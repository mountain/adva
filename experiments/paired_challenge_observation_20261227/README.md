# Same verdict, different answered challenge

Unmerged finite tool evidence for the existing Proposed occurrence-bound
resolution. No new word is introduced.

The [12-26 run](../replayed_challenge_evidence_20261226/README.md) measured
R1 and deliberately did not evaluate R2. This run freezes the
[contract](contract.json) before executing R2 once. R1 is read from the
pinned archive, not rerun. Both observations use the same previously pinned
checker definition prefix and one-case driver. R1 reverses the declared
role order; R2 additionally reverses the concrete source list.

Both full verdicts are `{"status":"Refused/RoleOrderMismatch"}`. Both
declare the same reversed `source_order`. Only the role order in
`sources` distinguishes the two within the declared projection grammar:
R1 is reference then native; R2 is native then reference. The empty
projection (scope and verdict only) and the declaration-only projection
cannot distinguish them. Of the four subsets of the two optional fields,
exactly the two containing ordered `source_roles` separate the pair;
the singleton is the unique inclusion-minimal subset in this grammar.
This does not establish that the field suffices for other inputs, or is
necessary among all alternative encodings.

The unchanged 12-26 receiver also admits the two diagonal applications
(R1 evidence to R1 and R2 evidence to R2), and rejects both crossed
applications. Each starts from the same two pending modeled occurrences.
Do not conflate the projection diagnostic with a new receiver or assume
that a matched refusal confers native or social authority.

## Replay

From the repository root with Node 24 and standard-library Python on Linux:

```sh
timeout 30s python3 experiments/paired_challenge_observation_20261227/run.py > /tmp/adva-paired-challenge.json
cmp /tmp/adva-paired-challenge.json experiments/paired_challenge_observation_20261227/evidence.json
```

[Evidence](evidence.json) retains the exact R2 stdout, R1 archive pin,
ordered coordinates, tested subsets, and application matrix.
[Measured costs](cost.json) are separate. One route, four candidate
projections, one checker call, four receiver applications, zero correction
replays. RSS is per-process peak; file length is not memory. Network,
authoring, output writes and persistence were not measured.

## Boundary and handoff

On 2026-12-27 main was unchanged at `6930599aa6132cdc5ec7165e0d1c8d8d09f3dee9`.
The open drafts were #232, #234 and #235; all eight workflows passed on
the preceding #235 head `4fc2ea8088a7ea41b4c898c546a0976b0231ead3`.
The merged 0122 finite custody policy and this unmerged handoff diagnostic
are distinct. No new general mathematical theorem is claimed. 0123's two
arithmetic hypotheses remain Proposed. This does not discharge 0090 coverage
or promote 0092, supply the 0120 construction target, or produce an M6 filler.
Additive zero, multiplicative unit, inversion and noncommutative arithmetic
history are not interpreted.

Mingli and later reviewers can inspect the smallest tested distinction
without reading the entire binding; for Jiamin the paired example is a
review aid, not measured use or a real objection's resolution. Stop expanding
this pair. Reuse the diagnostic only when a different obligation offers
concrete inputs that may preserve the current coordinates yet require
different continuation decisions.

Project-original under Unknown v0.3. Authored by Codex (OpenAI), submitted
through Mingli Yuan's authorized account proxy; not his review or endorsement.
