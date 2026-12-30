# Pair-schema eligibility frontier

Status: bounded finite audit returned Unknown; vocabulary Proposed.

## Frozen question

The 2026-12-20 join-key schema binding was verified on one profile-split
receiving pair and two context drifts. Its smallest residual was reuse on an
independently serialized second pair schema. This run asks whether any already
serialized candidate satisfies the exact predecessor format without creating a
new pair, conflating a context receipt with a pair, or rewriting existing
judgments.

Latest main remained 6930599aa6132cdc5ec7165e0d1c8d8d09f3dee9.
Draft PRs 235, 234 and 232 remained open. All workflows on the predecessor PR
235 head 5aba0ec8ca731cb6c4c6416c235318df0d466715 had completed successfully.
Research 0123's arithmetic words remained Proposed, and Research 0090 coverage
still blocked Research 0092 promotion.

## Result

The single bounded route audited exactly four source-pinned candidates against
seven coordinates:

1. independent existing source;
2. pinned raw source bytes;
3. two typed sides;
4. retained side outcomes;
5. explicit shared context;
6. one serialized pair object; and
7. non-placeholder evidence.

The result is **Unknown/NoIndependentSecondPairSchema**.

- The profile-split object satisfies the six structural coordinates but is the
  reference itself, hence not independent.
- The merged operator-lift receipt has an explicit context and pinned bytes,
  but only observations on one side.
- The merged proposed two-diagram adapter has two slots, but its digest values
  are placeholders, opaque bytes are absent, and native admissions/outcomes
  remain unimplemented.
- PR 234's historical-acceptance join is closest. Its two files have exact
  digests, typed sides, outcomes and six shared coordinates, but the exact
  predecessor binding accepts one pair_sha256 and there is no single
  self-contained pair serialization.

The last point is not a defect in historical acceptance join. It distinguishes
a legitimate composite-source relation from a single-object pair schema.

## Proposed word

**pair-schema eligibility frontier**

The word maps a finite source-pinned candidate inventory and an ordered
eligibility grammar to Eligible, ReferenceOnly, or Unknown with exact missing
coordinates. Its role is to prevent a context receipt, placeholder interface,
or multi-file join from being silently promoted to an independent pair schema.

The reference pair is its witness. Reuse applies the identical classifier to
the three independent candidates. A context_sha256 without two typed sides and
two diagram slots with placeholder digests are counterexamples to weaker
eligibility rules. Coordinate-set mismatch is Refused; a well-formed incomplete
candidate remains Unknown.

The 20-byte generic Unknown becomes a 1,247-byte typed frontier (+1,227 bytes).
This is a finite distinction, not a proof of expressive superiority or lower
solver cost.

## Replay and cost

    timeout 30s python3 experiments/pair_schema_eligibility_frontier_20261221/run.py

Expected status: Unknown/NoIndependentSecondPairSchema.

Measured corrected-free run: four candidates, 28 coordinate checks, input
validation 20,789,783 ns, formation 44,647 ns, verification 17,095 ns,
serialization 467,554 ns, and 23,286,159 ns total before final encoding.
Outcome size is 4,451 bytes; Linux process peak RSS is 10,240 KiB. There were
zero Rust calls and zero correction replays. Repository discovery, source
reading, authoring, network and persistence time were not measured.

## Boundaries and continuation

This is not a whole-repository absence theorem, mathematical theorem, native
admission, second-pair construction, composite binding, Research 0090
discharge, Research 0092 promotion, arithmetic-universality evidence,
hypothesized-arithmetic-truth evidence, or M6 filler. Additive zero and
multiplicative unit remain separate and unused.

The minimum next step is to define one versioned composite-source binding for
the existing historical-acceptance join, preserving both source digests and
side judgments. The alternative is to serialize one pair object explicitly.
Neither action may claim the two original files were always a single object.

Research direction by Mingli Yuan. Audit grammar, checker and bounded record by
Codex (OpenAI), submitted through Mingli Yuan's account as an authorized proxy.
Account transport is not endorsement, review or correctness.
