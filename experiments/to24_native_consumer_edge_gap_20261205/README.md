# Bounded native-consumer edge gap

Date: 2026-12-05

## Frozen question

The 2026-12-04 exact-command receipt establishes that the isolated
issuer-deferred intake candidate passes fourteen tests. This continuation asks
a different question: does that tested crate have a declared native consumer
edge through the root workspace and `adva-witness` surfaces?

The audit is frozen to four pinned surfaces: the root `Cargo.toml`, the
candidate manifest, `crates/adva-witness/Cargo.toml`, and
`crates/adva-witness/src/lib.rs`. PR #235's complete changed-path inventory and
default-branch symbol searches are retained as supporting observations. This
is not a whole-repository absence theorem.

Three routes are used: manifest and PR-path audit; module and symbol audit;
and a sixteen-case relation check with fresh isolated and complete fixtures.
Each route is limited to 30 seconds, sixteen cases and 100,000 nodes, with at
most one implementation correction replay.

## Result

The bounded status is `PassedBoundedNativeConsumerEdgeGap`; the real result is
`UnknownNativeIntegration/NoDeclaredConsumerEdge`.

The six declared edge coordinates are all false:

1. the candidate path is not a root workspace member;
2. the candidate declares its own isolated `[workspace]`;
3. `adva-witness` has no Cargo dependency on the candidate package;
4. `adva-witness` exports no candidate module;
5. no declared import or call consumes the parsing function;
6. no native integration test crosses that edge.

PR #235 changes 90 files, including the isolated candidate, but does not
change the root manifest, the `adva-witness` manifest, or its `lib.rs` export
surface. Searches of the default branch find zero package-name, parsing-
function, result-type, or status-constant occurrences. The successful
isolated execution receipt is retained rather than re-run.

Sixteen cases match. A fresh isolated candidate reuses the same Unknown
result. A complete fixture containing workspace, dependency, module, import,
call and integration-test edges returns `FixtureNativeConsumerEdgeChecked`.
Six single-edge mutations remain `UnknownNativeIntegration/IncompleteConsumerEdge`;
coordinate, evidence, surface, workspace-mode and scope drift are refused.

## Proposed word

`native-consumer edge gap` is **Proposed**.

- Role: retain which exact dependency and call edges are absent between a
  tested candidate and one declared native consumer.
- Input: a successful isolated execution receipt plus pinned workspace,
  dependency, module, call and integration-test surfaces.
- Output relation: `NativeConsumerEdgeChecked`,
  `UnknownNativeIntegration/NoDeclaredConsumerEdge`,
  `UnknownNativeIntegration/IncompleteConsumerEdge`, or one exact refusal.
- Applicability: a candidate whose isolated behavior is checked but whose
  native consumption has not been established.
- Witness: six false primary coordinates, sixteen matched cases, one fresh
  isolated reuse and one complete fixture control.
- Counterexample/refusal: a complete pinned six-edge chain refutes the gap on
  that surface set; partial chains remain incomplete; coordinate, evidence,
  surface or scope drift is refused.
- Expansion/replay: replay the isolated receipt, inspect the exact manifests
  and module surfaces, enumerate all six edges, and evaluate without composing
  authority across surfaces.
- Residual: the audit is exhaustive only over the four pinned surfaces and PR
  path inventory. It creates no native edge and does not rule out a future
  consumer elsewhere.

The 28-byte `{"isolated_tests":"passed"}` projection collapses six edge
coordinates. The 320-byte typed gap projection costs 292 additional bytes and
separates six finite controls beyond the primary case. No general
expressivity, minimality, performance, security or social-trust theorem is
claimed.

## Status boundaries

Main remains `6930599aa6132cdc5ec7165e0d1c8d8d09f3dee9`. The finite TO24
calculation remains merged mathematics. The candidate, exact-command receipt
and this audit are unmerged finite tool evidence in draft PR #235.

The 2026-12-04 ordinary CI failure is unrelated to the candidate: Python 3.13
timed out a pre-existing Java continuation crosscheck after ten seconds;
Rust, Python 3.11, Python 3.12, publication-boundary and machine-dependency
jobs passed. No broad retry is used here.

Research 0090 coverage remains open, so Research 0092 all-fillings closure and
vocabulary promotion remain blocked. Research 0123's
`arithmetic-universality` and `hypothesized-arithmetic-truth` remain Proposed.
No issuer, receipt authority, registration, equality, higher cell or M6 filler
is obtained.

## Costs and replay

The verifier constructed 58 recorded nodes. Primary evaluation used 91,590
ns; fresh reuse 6,623 ns; sixteen-case validation 47,609 ns; first-pass
serialization and write 168,514 ns. The serialized result is 5,307 bytes and
local process peak RSS is 9,984 KiB. Connector latency was not measured. No
implementation correction replay was used.

```sh
timeout 30s python3 experiments/to24_native_consumer_edge_gap_20261205/verify.py
```

Expected status: `PassedBoundedNativeConsumerEdgeGap` with real result
`UnknownNativeIntegration/NoDeclaredConsumerEdge`.

Authorship: research direction by Mingli Yuan; contract, checker, controls and
report authored by Codex (OpenAI), submitted through Mingli Yuan's account as
an authorized proxy.
