# Bounded authority-separated genesis intake adapter

Date: 2026-12-01

## Dependency snapshot

- `mountain/adva` main: `6930599aa6132cdc5ec7165e0d1c8d8d09f3dee9`
- continuation: open draft PR #235 at predecessor head `670686ac47467f98fc7f656d7f2e45f6e7e2fc84`
- predecessor word: `native genesis intake frontier`
- predecessor input SHA-256: `42f564d4140a453fec2b62650aeb8387046ff0d9d60912a5ff8bd04cb4e77070`
- predecessor run SHA-256: `4912beb1eb52267797e9368e5f16a85bebd0def4225d4562e93b398a8ab7d136`
- predecessor outcome SHA-256: `c157771cb97e5f20c6601e1bc6007ac4698a01919d740e3f553e7008a7a9387c`
- payload source outcome SHA-256: `0403153d6b515a9653ec82abacee566a48ebccfdebd35667707f29bbafdad844`

Main and the open draft set were reread before freezing this run. PR #235 was
open, draft, unmerged and mergeable. Its predecessor CI, Publication boundary
and Machine dependency continuity workflows all completed successfully.

`AGENTS.md`, the research engineering agenda, claim registry, Research 0090,
0092 and 0123, the exact `inquiry.rs` blob, and the 2026-11-29 and 2026-11-30
experiments were checked again. Main and the pinned guidance blobs are
unchanged. Research 0090 coverage remains open; Research 0092 all-fillings
closure and vocabulary promotion remain blocked. Research 0123's
`arithmetic-universality` and `hypothesized-arithmetic-truth` remain Proposed.

The finite TO24 fourteen-face boundary remains merged mathematics. PR #235
contains unmerged finite experiments. This continuation changes no stable
semantic code and adds no claim-registry entry.

## Frozen question and budget

Can an external adapter reuse only the parent/sequence/digest structure of
`InquiryFrontierV0` to parse and bind the complete externally proposed target
genesis payload, while keeping all of the following separate?

1. structural precedent;
2. target-authority issuer;
3. adapter-scoped receipt drafting;
4. native target registration.

The contract freezes canonical JSON and SHA-256 equality, positive successor
ordinal, owner version zero, the creation-only constitutive rule, explicit
external proposal mode, and `registration_requested=false`. It has three
routes and sixteen declared cases. The budget allowed 30 seconds per route,
100,000 nodes and one correction replay. The checker constructed 68 declared
nodes and used the one permitted correction replay to fix the serialized-byte
measurement; no mathematical case or result changed.

This arithmetic domain is only canonical-byte equality and an ordinal guard.
It does not use additive cancellation or multiplicative normalization, and it
does not establish an arithmetic truth.

## Structural precedent, not authority

The exact native precedent is:

| Item | Retained value |
|---|---|
| type | `InquiryFrontierV0` |
| path | `crates/adva-witness/src/inquiry.rs` |
| Git blob | `df6fd8a1191f49417b79ea9e564ad77ceae2a278` |
| reusable shape | parent digest, positive sequence, deterministic digest |
| target-authority scope | none |

The adapter therefore requires an explicit `authority_separation_guard`. The
Inquiry type or its source blob cannot appear as an issuer identity or issuer
authority receipt. This retains a useful native pattern without relabelling
hypothesis-transition authority as target-genesis authority.

## Result

Status: `PassedBoundedAuthoritySeparatedGenesisIntakeAdapter`.

### Route 1: real predecessor

The adapter verified both predecessor runs, extracted the complete 2026-11-29
successor payload and recomputed its digest as
`0dfab6394036aedce6f9c36712aa0f0df459ee5d1222d552f2a55a1957038815`.
The payload was successfully parsed and bound, but the real record contains no
independent target-authority issuer. Its exact result is therefore:

`UnknownIntake/IndependentIssuerRequired`

The residual contains only `independent_target_authority_issuer`, and records
`registration_performed=false`. No receipt is drafted for the real target.

### Route 2: isolated issuer fixture

An explicitly non-native, fixture-only independent issuer produced an
adapter-scoped draft receipt with digest
`fcfd63d0779548f8cba5f99e632437685e8da68ace1d0dbd09b522bf0b333bce`.
Its exact result is:

`FixtureIntakeChecked/RegistrationForbidden`

The receipt binds parent target, successor target, complete payload digest,
authority-origin envelope, positive ordinal and issuer receipt. It also binds
`scope=AdapterOnly` and `registration_performed=false`. This is a sensitivity
fixture; it is not an Adva issuer, native receipt or target registration.

### Route 3: fresh reuse

The same word was reused on a fresh parent, owner, origin and ordinal. The
fresh draft receipt digest is
`bbd42a31c28b429e70c5df642e2c37badc8d238780a1f070b7014f16dfc6b320`,
distinct from the first fixture receipt, with the same exact result
`FixtureIntakeChecked/RegistrationForbidden`.

All sixteen declared cases matched. Changed structural pins, borrowed Inquiry
authority, missing separation guard, registration, filler, payload tamper,
invalid ordinal, owner-version drift, constitutive-rule drift,
non-retroactivity removal, issuer-scope escalation and adapter-kind escalation
are refused. The real missing-issuer case remains Unknown rather than being
forced into success or refusal.

## Proposed word

**authority-separated genesis intake adapter** is retained as Proposed.

- **Role:** parse and bind a complete external target-genesis proposal while
  keeping structural precedent, issuer authority and registration as separate
  typed concerns.
- **Input:** complete genesis payload and digest, exact `InquiryFrontierV0`
  structural pin, authority-separation guard, optional independent issuer,
  `registration=false` and `filler=false`.
- **Output relation:** `UnknownIntake` when issuer evidence is absent,
  `FixtureIntakeChecked` with an adapter-only draft receipt for an isolated
  issuer, or one exact refusal.
- **Applicability:** canonical JSON and SHA-256 syntax with positive ordinal,
  owner version zero, creation-only rule, external proposal mode and no
  registration.
- **Witness:** one exact real Unknown, two distinct independently-issued
  fixture draft receipts, exact pins and sixteen matched cases.
- **Counterexample/refusal:** borrowed Inquiry authority, a changed structural
  pin, missing separation guard, issuer scope escalation, payload tamper,
  registration request or filler claim is refused.
- **Expansion/replay:** verify both predecessors and source pins; validate exact
  shapes; recompute the payload digest; check separation and registration
  guards; require an independent issuer before drafting an adapter-only
  receipt; replay all refusal mutations.
- **Residual:** the real target still lacks an independent issuer and any
  native receiver/registration path. Fixture receipts do not transfer
  authority. No Research 0090 coverage, Research 0092 promotion, arithmetic
  universality or hypothesized arithmetic truth follows.

## Finite comparison

The bare genesis payload serializes to 522 bytes. It cannot retain structural
pin provenance, authority separation, independent issuer scope, registration
refusal, filler refusal or the real Unknown residual. Nine controls beyond the
primary case collide under that bare projection.

The typed fixture adapter request is 1,345 bytes, an additional 823 bytes. In
this finite suite the added fields distinguish the Unknown, fixture success and
scope-specific refusals. This is not a general expressivity, minimality,
security, performance or native-integration theorem.

## Measured costs

| Component | Retained cost |
|---|---:|
| predecessor verification | 2,207,054 ns |
| source-pin validation | 1,863 ns |
| real parse and Unknown formation | 30,686 ns |
| first fixture formation and validation | 40,512 ns |
| fresh reuse formation and validation | 49,385 ns |
| sixteen-case validation | 232,492 ns |
| whole run before serialization | 3,143,037 ns |
| serialization latency | unmeasured; setup-only timer rejected |
| serialized outcome | 10,997 bytes |
| process `ru_maxrss` before serialization | 10,496 KiB |
| correction replays | 1 |

File size is not used as a peak-memory proxy. Repository-query latency is
unmeasured because the connector did not expose it; exact paths, Git blobs,
workflow states and predecessor hashes are retained instead.

## Claim boundary and next obligation

This is exhaustive only over sixteen declared cases and two fixture issuers.
It does not implement or prove a native receiver, issuer, registry, admission,
discharge, semantic equality, higher cell or filler. The positive receipts are
fixture-only adapter drafts, while the real target remains Unknown.

The smallest next step is one native parsing boundary test that accepts the
same complete payload as inert bytes and returns the exact
`IndependentIssuerRequired` residual. It must still perform no target
registration. Only after that boundary exists should a separately reviewed
issuer interface be frozen.

## Replay

```sh
timeout 30s python3 experiments/to24_authority_separated_genesis_intake_adapter_20261201/run.py
```

Expected status: `PassedBoundedAuthoritySeparatedGenesisIntakeAdapter`.

Authorship: research direction by Mingli Yuan; adapter contract, checker,
controls, outcome and report authored by Codex (OpenAI), submitted through
Mingli Yuan's account as an authorized proxy.
