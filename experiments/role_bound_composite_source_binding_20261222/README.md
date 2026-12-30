# Role-bound composite-source binding

Status: bounded finite external construction passed; vocabulary Proposed.

## Frozen question and dependency state

On 2026-12-22, merged `main` remained
`6930599aa6132cdc5ec7165e0d1c8d8d09f3dee9`. Draft PRs 235, 234 and 232
remained open. All eight workflows on the previous PR 235 head
`769218aa0583ea1d76f72c8b5759ca161c739fdd` had completed successfully.

The 2026-12-21 eligibility audit returned
`Unknown/NoIndependentSecondPairSchema`. Its closest candidate was PR 234's
historical acceptance join: two exact files with typed sides, retained outcomes
and six shared coordinates, but no single pair serialization. The residual
explicitly allowed a separately specified composite-source binding provided it
did not rewrite either judgment or claim that the files were always one object.

This run asks exactly that question. It does not search for a second pair,
rerun Rust, reopen the historical workflow, or expand the arithmetic domain.
Research 0123's `arithmetic-universality` and
`hypothesized-arithmetic-truth` remain Proposed. Research 0090 coverage remains
open and still blocks Research 0092 promotion.

The frozen objects, types, quantifier, arithmetic domain, candidate grammar,
criteria, source pins and budget are in [`contract.json`](contract.json). One
route, six fixed cases, zero search nodes, a 30-second limit, and at most one
implementation correction were declared before execution.

## Inputs

The local source copies are exact project-first-party bytes fetched from draft
PR 234 head `b4fcc2617a9cb37c639a88a28952c0be967fd9d4`:

| role | PR 234 file | git blob | raw SHA-256 | bytes |
| --- | --- | --- | --- | ---: |
| `reference-retrieval` | `historical-acceptance-join-20261119/reference-receipt.json` | `779558820e6df5fc053b34b57bee38278b7533f3` | `13f7b34acd9d9f231f992dd41508a91175a9d8e4f481fc325ecfb27e50614c79` | 676 |
| `pinned-native-workflow` | `historical-acceptance-join-20261119/native-evidence.json` | `c096e62a0e945c978c471edfad1645bf19b1e523` | `03ea0fee7464b4917aa4f66e15599d6d2574548c6fa07e0f9c30f817db48e72f` | 2,408 |

The source schemas stay distinct. The binding compares only the six declared
shared coordinates: repository, fixture path, fixture git blob, fixture byte
count, fixture SHA-256 and byte budget. It retains, without equating, the
retrieval result on the left and the workflow conclusion, case, consumer
outcome and native outcome on the right.

## Result

`PassedBoundedRoleBoundCompositeSourceBinding`.

The exact case returns:

```text
CompositeSourceBound/NoSingleObjectIdentity
```

The emitted [`binding.json`](binding.json) has schema
`adva.research.role-bound-composite-source-binding.v0`, authority
`ExternalCompanionOnly`, explicit source order, both raw-source identities,
typed extraction paths, five side judgments, six promotion guards and
`single_object_identity: false`. Its internal compact-body binding digest is
`46aaf2d1270b780b9f4e2d810fddfd30343bdb8d99cc43718dc0fb5b1cdd3c2c`.
The pretty serialized file is 3,736 bytes with SHA-256
`5e026a91c96360ac751b21b48f21f55a3384b8e48155b290f62f4a6daeea74db`.

Six fixed instances matched:

| instance | result |
| --- | --- |
| exact | `CompositeSourceBound/NoSingleObjectIdentity` |
| fresh proposed context with changed fixture digest | `Refused/CompositeJoinContextDrift` |
| reversed source roles | `Refused/RoleOrderMismatch` |
| changed native source bytes | `Refused/SourceDigestMismatch` |
| changed right extraction path | `Refused/ExtractionPathMissing` |
| `single_object_identity: true` | `Refused/PrematureSingleObjectIdentity` |

The fresh reuse is deliberately modest: it is a new proposed join-context
instance over the same pinned composite source. It is not an independently
sourced second pair. The changed fixture digest is refused without altering
either historical source.

## Proposed word

**role-bound composite-source binding** (`Proposed`)

- **Role:** bind independently serialized evidence sources into one replayable
  relation while preserving roles, order, raw identities, extraction paths,
  side judgments and the absence of a single recovered historical object.
- **Input:** ordered source roles; repository, commit, path, blob, raw-digest
  and schema pins; typed left/right paths; side-judgment paths; and an optional
  proposed join context.
- **Output:** `CompositeSourceBound/NoSingleObjectIdentity` with joined context
  and retained side judgments, or one coordinate-specific refusal.
- **Applicability:** all raw bytes, schemas, roles and order match; extraction
  paths resolve with the declared types; joined values agree; side judgments
  exist; and `single_object_identity` is false.
- **Witness:** the exact two PR 234 source files at six shared coordinates and
  five side-specific judgments.
- **Fresh reuse:** one new proposed context changes only `fixture_sha256` and
  is refused as context drift.
- **Counterexample/rejection boundary:** reversing roles leaves the sorted
  source-digest projection unchanged but is refused by the full binding.
  Raw-source, extraction, schema, type, joined-value, side-judgment, binding
  digest, context or identity-claim drift is also refused specifically.
- **Expansion/replay:** check raw source pins and schemas, check the binding
  digest, resolve and compare each typed join coordinate, retain each side
  judgment without equating it, compare any proposed context, and emit no
  identity or current-acceptance promotion. Run the command below.
- **Residual:** this is an external companion to two unmerged PR 234 files,
  not an independent second pair source, native admission, authenticated
  producer identity, current acceptance, temporal freshness theorem, 0090
  coverage, 0092 promotion, arithmetic result or M6 filler.

## Finite comparison and cost

The baseline projection is only the sorted pair of raw source digests. It is
154 compact bytes. The complete typed binding is 2,699 compact bytes, an added
2,545 bytes. In this six-case suite the baseline cannot distinguish role
reversal; the full binding refuses it. This is a finite distinction, not a
formal expressive-power theorem or a solver-cost reduction claim.

The retained run measured:

| phase | nanoseconds |
| --- | ---: |
| input parsing and source-pin validation | 486,566 |
| binding formation | 495,153 |
| primary evaluation | 370,669 |
| fresh-context reuse | 219,659 |
| six-case construction and validation | 351,334 |
| result-object initial serialization | 24,075 |
| total before final encoding | 3,461,996 |

There were six fixed cases, zero search candidates/nodes, zero Rust calls and
zero implementation-correction replays. Linux process `ru_maxrss` was 11,008
KiB. The outcome is 7,106 bytes with SHA-256
`429409aa159dc93071d45b596416ff39b04600bc9a4a3770ce14c01bc14232af`.
File sizes are serialization costs, not peak-memory estimates. Repository
discovery, network retrieval, authoring, persistence, physical energy and human
utility were not measured.

## Replay

From the repository root:

```sh
timeout 30s python3 experiments/role_bound_composite_source_binding_20261222/run.py
```

Exact stdout from the retained run:

```json
{"binding_bytes": 3736, "binding_sha256": "46aaf2d1270b780b9f4e2d810fddfd30343bdb8d99cc43718dc0fb5b1cdd3c2c", "cases": 6, "outcome_bytes": 7106, "outcome_sha256": "429409aa159dc93071d45b596416ff39b04600bc9a4a3770ce14c01bc14232af", "peak_rss_kib": 11008, "status": "PassedBoundedRoleBoundCompositeSourceBinding"}
```

The machine-readable case results and complete costs are in
[`outcome.json`](outcome.json).

## Claim boundary and concrete help

This establishes only a finite external record construction over two pinned
unmerged files. It proves no mathematics and does not change either historical
source judgment. Additive zero and multiplicative unit remain different types
and are unused; zero points, inversion, noncommutative order and arithmetic
history are not evaluated. Local evidence agreement produces no M6 filler.

For Mingli Yuan and later agents, the binding gives an exact way to continue
from a legitimate multi-file relation without falsifying its provenance into a
single pair object. For Jiamin Zhao, the transferable problem-forming pattern
is narrower: when two records support one decision, preserve which record says
what and reject role-swapped or context-drifted reuse. No actual Jiamin task or
measured user benefit is supplied here.

The smallest next step is an independent checker that consumes only the two
raw source files plus `binding.json` and reproduces the six classifications.
It should not import this Python evaluator or create a new native authority.

Research direction by Mingli Yuan. Binding grammar, checker, Proposed term and
record by Codex (OpenAI), submitted through Mingli Yuan's GitHub account as an
authorized proxy. Account transport is not endorsement, review or correctness.
