# Bounded native genesis intake frontier

Date: 2026-11-30

## Dependency snapshot

- `mountain/adva` main: `6930599aa6132cdc5ec7165e0d1c8d8d09f3dee9`
- continuation: open draft PR #235 at predecessor head `6e23e19c183dc866632986845f274d7e52f3fe01`
- predecessor word: `genesis-stamped target successor`
- predecessor input SHA-256: `e0c64f69491294266db4ab303158e3dd9320334c8512e381001ceb067ba18099`
- predecessor run SHA-256: `af706920e3fe221bd6a1adfef32da717bf4cabd6006314e1be9c87163b412435`
- predecessor outcome SHA-256: `0403153d6b515a9653ec82abacee566a48ebccfdebd35667707f29bbafdad844`

Main and the open draft set were reread before freezing this run. PR #235 was
open, draft, unmerged and mergeable. Its predecessor CI, Publication boundary
and Machine dependency continuity workflows all completed successfully.

`AGENTS.md`, the research engineering agenda, claim registry, Research 0090,
0092, 0118, 0121, 0122 and 0123, and the 2026-11-29 experiment were checked
again. Research 0090 coverage remains open; Research 0092 all-fillings closure
and vocabulary promotion remain blocked. Research 0123's
`arithmetic-universality` and `hypothesized-arithmetic-truth` remain Proposed.

The finite TO24 fourteen-face boundary remains merged mathematics. PR #235
contains unmerged finite experiments. This continuation changes no stable
semantic code and adds no claim-registry entry.

## Frozen question and budget

Among six exact source-pinned native Adva surfaces, does any one:

1. accept the complete genesis-stamped successor payload;
2. bind the parent and a positive successor ordinal;
3. validate the authority-origin envelope;
4. obtain authority from an issuer independent of the request;
5. issue one receipt binding parent, successor, payload and origin;
6. register the successor as a target version while retaining the parent?

The frozen profile has ten ordered capabilities. The audit covers six native
Rust surfaces, their diagnostic but unauthorized capability union, one
fixture-only complete receiver, one fresh issuer-missing receiver and thirteen
cases. Three discovery routes were used: successor/parent/target-transition
symbols; version/receipt/authority/admission symbols; and Rust source-directory
inventory followed by exact candidate inspection.

The budget allowed three routes, 30 seconds, 100,000 nodes and one correction
replay. The checker constructed 75 nodes and used no correction replay. Search
connector latency was not exposed and is therefore not reported as measured
time; the exact routes, paths and returned Git blobs are retained.

## Source-pinned native precedents

| Surface | Blob | Retained native precedent | Scope boundary |
|---|---|---|---|
| `inquiry.rs` | `df6fd8a…` | parent frontier, sequence, next-frontier digest | inquiry vocabulary only |
| `problem_value.rs` | `9c02060e…` | parent frontier, sequence, admitted-candidate transition | finite problem/value search only |
| `hypothesis_formation.rs` | `310034d9…` | parent digest, sequence, formation transition | six-crossing hypothesis formation only |
| `closure_transport.rs` | `8b411ca1…` | source/result/content receipt digests | polynomial-closure certificate transport only |
| `data_machine_v2.rs` | `a3897989…` | versioned capacity profile and next-state digest | bounded data-machine profile only |
| `persistence.rs` | `2c11dc8b…` | versioned document digest and atomic-save receipt | neutral research-document persistence only |

These are positive native precedents. Their scopes are not composed into target
authority. In particular, a closure transport receipt, inquiry save receipt,
data-machine version marker or document save receipt cannot be relabelled as a
target genesis receipt.

## Result

Status: `PassedBoundedNativeGenesisIntakeFrontier`.

No declared candidate covers the complete ten-capability profile. The closest
domain-specific precedents are:

- `inquiry-frontier-transition-v0`;
- `problem-value-transition-v0`;
- `hypothesis-formation-transition-v0`.

Each retains a native Rust boundary, parent digest, successor sequence,
deterministic successor digest and immutable parent. Each still lacks the five
target-genesis-specific capabilities below.

Even the diagnostic union of all six candidates lacks exactly:

1. `complete_genesis_payload_intake`;
2. `authority_origin_validation`;
3. `independent_target_authority_issuer`;
4. `genesis_receipt_binding_parent_successor_payload_origin`;
5. `target_version_registration`.

The union is explicitly unauthorized. It is a diagnostic set union, not a
mechanism or a proof that the surfaces compose.

The evaluator was reused on a fresh fixture-only receiver carrying all ten
capabilities and returned `ReceiverShapeComplete/FixtureOnly`. Removing only
the independent issuer returned `ReceiverGap/DeclaredSurfaceIncomplete`. This
checks that the evaluator is neither vacuously negative nor insensitive to the
authority boundary; it creates no Adva receiver.

All thirteen declared cases matched. Pin drift, malformed capability claims,
cross-surface authority composition, borrowed receipts, version-marker
promotion, premature target registration and premature filler are refused.

## Proposed word

**native genesis intake frontier** is retained as Proposed.

- **Role:** retain the exact native capabilities missing between an external
  genesis-stamped successor and a target-version receiver without composing
  domain-specific precedents into authority.
- **Input:** one external successor coordinate, ordered receiver profile,
  exact source-pinned candidate surfaces and a non-composition rule.
- **Output relation:** `ReceiverShapeComplete` for the fixture-only complete
  shape, `ReceiverGap` with an ordered residual, or a scope-specific refusal.
- **Applicability:** only the six declared Rust surfaces, three discovery
  routes, exact Git blobs and frozen ten-capability profile.
- **Witness:** six candidate residuals, five-capability union residual, three
  closest precedents, thirteen matched cases and two fresh fixture checks.
- **Counterexample/refusal:** a generic transition, save receipt,
  closure-transport receipt or data-machine version does not validate target
  authority origin or register a target version.
- **Expansion/replay:** verify predecessor and source pins; validate each
  supported subset; subtract it from the ordered profile; compute but never
  authorize the union; retain scope evidence; replay complete and
  issuer-missing fixtures with `timeout 30s python3 run.py`.
- **Residual:** no complete native intake, origin validator, independent
  target-authority issuer, complete genesis receipt or target registration was
  found in this declared scope. No admission, discharge, equality, higher cell,
  filler, Research 0090 coverage, Research 0092 promotion or Research 0123
  evidence follows.

## Finite comparison

The candidate-name inventory serializes to 249 bytes. It does not retain source
pins, supported and missing capabilities, mechanism scopes, closest precedents,
union residual or the non-composition guard. Ten controls beyond the primary
case collide under that projection.

The complete typed frontier is 6,065 bytes, an additional 5,816 bytes. It
separates the frozen suite, but this is not a general expressivity, minimality,
performance or repository-completeness theorem.

## Measured costs

| Component | Retained cost |
|---|---:|
| predecessor verification | 1,558,296 ns |
| source-pin validation | 5,989 ns |
| matrix formation and audit | 60,015 ns |
| fresh-instance reuse | 25,430 ns |
| thirteen-case validation | 33,956 ns |
| whole run before serialization | 2,182,227 ns |
| serialization | 968,065 ns |
| serialized outcome | 15,722 bytes |
| process `ru_maxrss` before serialization | 10,240 KiB |
| correction replays | 0 |

File size is not used as a peak-memory proxy. Repository-query latency is
unmeasured because the connector did not expose it.

## Claim boundary and next obligation

This is exhaustive only over six declared source-pinned surfaces and three
frozen discovery routes. It is not a whole-repository absence theorem and does
not show that a native receiver cannot be implemented. Existing domain-specific
transitions remain valid positive precedents.

The minimum next step is to freeze one exact external-to-native adapter
contract using the closest `InquiryFrontierV0` pattern. It must add the five
missing capabilities without borrowing inquiry's hypothesis authority or
registering anything. The first implementation target should be parser and
refusal checking only; native target registration remains a separate reviewed
decision.

## Replay

```sh
timeout 30s python3 experiments/to24_native_genesis_intake_frontier_20261130/run.py
```

Expected status: `PassedBoundedNativeGenesisIntakeFrontier`.

Authorship: research direction by Mingli Yuan; finite capability audit,
checker, controls, outcome and report authored by Codex (OpenAI), submitted
through Mingli Yuan's account as an authorized proxy.
