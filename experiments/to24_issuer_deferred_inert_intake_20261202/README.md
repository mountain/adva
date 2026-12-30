# Bounded issuer-deferred inert intake candidate

Date: 2026-12-02

## Dependency snapshot

- `mountain/adva` main: `6930599aa6132cdc5ec7165e0d1c8d8d09f3dee9`
- continuation: open draft PR #235 at predecessor head `02243e75305ad90d4a25ee83e8597cd8c3573ef2`
- predecessor word: `authority-separated genesis intake adapter`
- predecessor README SHA-256: `683d591cff0b0c86ef5f8d4e620bdd814be0980718cb2635c74f713d3fd97a03`
- predecessor input SHA-256: `23b4e2a6c19128781df5eedefe8b4d0092153f7e2486296176943f12ce3979f6`
- predecessor run SHA-256: `14ed2049d70fe66c3dfa7284c258e500e971dd181a159ddbe44405e9bca93414`
- predecessor outcome SHA-256: `bb9e3d7f45b15eff21ca33eb76ba373d06929cb37f09616e917b8333045dedc9`

Main and the open draft set were reread before freezing this run. PR #235
remained open, draft, unmerged and mergeable. CI run 1122, Publication boundary
run 618 and Machine dependency continuity run 324 for the predecessor head all
completed successfully.

`AGENTS.md`, the research engineering agenda, claim registry, Research 0090,
0092 and 0123, the exact `adva-witness` manifest and `inquiry.rs`, and the
2026-12-01 experiment were checked again. Main and all pinned guidance blobs are
unchanged. Research 0090 coverage remains open; Research 0092 all-fillings
closure and vocabulary promotion remain blocked. Research 0123's
`arithmetic-universality` and `hypothesized-arithmetic-truth` remain Proposed.

The finite TO24 fourteen-face boundary remains merged mathematics. PR #235
contains unmerged finite experiments. This continuation changes no stable
semantic code and adds no claim-registry entry.

## Frozen question and budget

Can one isolated Rust candidate decode the complete adapter-bound genesis
payload and return an exact independent-issuer residual without defining or
performing receipt issuance or target registration?

The three frozen routes are:

1. Rust source-shape and non-promotion audit;
2. independent Python reference behavior and fresh-instance reuse;
3. local `cargo`/`rustc` execution when the toolchain exists.

The suite declares fourteen behavior cases, 61 nodes, at most 30 seconds per
route, at most 100,000 nodes and one possible correction replay. No correction
replay was used.

The arithmetic domain is only JSON shape, unsigned ordinal and version checks,
64-character hexadecimal syntax, and exact string equality. It does not use
additive cancellation, multiplicative normalization or any arithmetic truth.

## Candidate boundary

The isolated candidate is a small Rust 2024 library with the same `serde` and
`serde_json` dependency versions already declared by `adva-witness`. It defines:

- strict `deny_unknown_fields` payload and owner types;
- one `parse_issuer_deferred_genesis_v0` entry point;
- exact schema, digest-syntax, ordinal, owner, origin, rule, guard and mode
  checks;
- one positive output status:
  `ParsedGenesis/IndependentIssuerRequired`;
- typed parse errors for every declared invalid coordinate.

The source defines no issuer transition, genesis receipt, target registration
or filler. The externally bound SHA-256 coordinate is retained as data; digest
recomputation remains the upstream adapter's responsibility.

## Result

Overall status: `UnknownExecution/RustToolchainUnavailable`.

This is a deliberately mixed result:

- candidate source audit:
  `CandidateSourceShapeChecked/NoPromotionSurface`;
- independent Python reference cases: 14/14 matched;
- fresh parent/owner/ordinal reuse:
  `ParsedGenesis/IndependentIssuerRequired`;
- local Rust compilation and unit tests: **not run**, because neither `cargo`
  nor `rustc` exists in the execution environment.

The source audit and reference suite are positive construction evidence, but
they do not establish Rust behavioral correctness. The absence of a local
toolchain is retained as an execution residual rather than hidden behind CI or
reported as a successful native implementation.

The fourteen cases cover the real payload, fresh reuse, unknown and missing
fields, wrong schema, empty parent, malformed external digest, zero ordinal,
empty or version-drifted owner, empty origin, rule drift, removed
non-retroactivity and creation-mode drift. Adding a registration request is an
unknown field and is refused at decode.

## Proposed word

**issuer-deferred inert intake** is retained as Proposed.

- **Role:** name a native-boundary phase that may decode a complete genesis
  proposal while being structurally unable to issue authority, receipts or
  target registration.
- **Input:** genesis JSON bytes plus an externally bound 64-hex payload digest.
- **Output relation:** `ParsedGenesis/IndependentIssuerRequired` or one typed
  parse refusal; never an authority or registration result.
- **Applicability:** complete version-zero creation-time payloads at an isolated
  Rust parser boundary. Digest recomputation remains upstream.
- **Witness:** one Rust candidate source, source non-promotion audit, fourteen
  matched independent reference cases and one fresh reuse.
- **Counterexample/refusal:** unknown/missing fields, wrong schema, malformed
  external digest, zero ordinal, or owner/origin/rule/guard/mode drift.
- **Expansion/replay:** verify predecessor and pins; inspect the candidate;
  audit required fields and forbidden promotions; replay the reference suite;
  when a Rust 1.85 toolchain exists, run the exact Cargo command and retain the
  compiler/test output.
- **Residual:** Rust compilation and execution are unperformed; the candidate
  is not integrated into `adva-witness`; no issuer, receipt, registration,
  Research 0090 coverage, Research 0092 promotion, arithmetic universality or
  hypothesized arithmetic truth follows.

## Finite comparison

The bare `{"json_decodable": true}` projection serializes to 29 bytes and
collides with all thirteen controls beyond the primary. It cannot distinguish
schema, digest, ordinal, owner, origin, rule, guard, mode or authority-residual
failures.

The issuer-deferred record is 613 bytes, an additional 584 bytes. It separates
those coordinates in this finite reference suite, but this is not a general
expressivity, minimality, performance, Rust-correctness or integration theorem.

## Measured costs

| Component | Retained cost |
|---|---:|
| predecessor verification | 371,410 ns |
| source-pin validation | 4,396 ns |
| candidate source audit | 63,386 ns |
| fourteen-case reference validation | 52,849 ns |
| fresh reuse | 3,976 ns |
| toolchain probe | 166,191 ns |
| whole run before serialization | 772,035 ns |
| first-pass serialization and write | 303,758 ns |
| serialized outcome | 9,456 bytes |
| process `ru_maxrss` before serialization | 11,264 KiB |
| correction replays | 0 |

File size is not used as a peak-memory proxy. Repository-query latency was not
exposed and is unmeasured. Rust construction, compilation and test costs are
also unmeasured because the toolchain is absent.

## Claim boundary and next obligation

The source-shape audit is not a compiler, type checker or borrow checker. The
Python evaluator is an independent finite reference model, not proof of Rust
behavioral equivalence. The candidate is not linked from `adva-witness`, and no
native target, issuer, receipt, registry, admission, discharge, equality,
higher cell or filler is constructed.

The minimum next step is a single execution of the retained Cargo command in a
Rust 1.85 environment. A failed compile or test must be preserved as a replayable
failure. Only after all fourteen Rust tests pass should one consider a separate,
reviewed proposal to place the same parser behind an `adva-witness` module
boundary; registration must remain absent.

## Replay

Reference and source audit available here:

```sh
timeout 30s python3 experiments/to24_issuer_deferred_inert_intake_20261202/run.py
```

Exact Rust command, currently unrun:

```sh
timeout 30s cargo test --manifest-path experiments/to24_issuer_deferred_inert_intake_20261202/Cargo.toml
```

Expected current reference status:
`UnknownExecution/RustToolchainUnavailable`.

Authorship: research direction by Mingli Yuan; candidate contract, Rust source,
reference checker, controls, outcome and report authored by Codex (OpenAI),
submitted through Mingli Yuan's account as an authorized proxy.
