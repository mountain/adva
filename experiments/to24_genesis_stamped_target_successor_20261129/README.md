# Bounded genesis-stamped target successor

Date: 2026-11-29

## Dependency snapshot

- `mountain/adva` main: `6930599aa6132cdc5ec7165e0d1c8d8d09f3dee9`
- continuation: open draft PR #235 at predecessor head `561ccb67a87ebb00eea28f37987075cc0ccf14bc`
- predecessor word: `typed target-authority origin envelope`
- predecessor input SHA-256: `8b38771e1bfeffe2d0148005a7122d9caefddd5c29df768ff6cdc60036e95ce3`
- predecessor run SHA-256: `f2aeb2a272ee9abb84f5cca622ebb507461aa1a4193bc5a9148d7159c7d20396`
- predecessor outcome SHA-256: `53b24633cbb4ce7d2f874796ff71dd6875013ec4d693ee8f8c2b561ffb277142`
- current A3 parent digest: `114c136690b27063a8e7b3da111e699b8fe437cac488122079110d9bd54a275c`

Main and the open draft set were reread before freezing the run. PR #235 was
open, draft, unmerged and mergeable. CI, Publication boundary and Machine
dependency continuity on the predecessor head all passed. `AGENTS.md`, the
research engineering agenda, claim registry, Research 0090, 0092, 0118, 0121,
0122 and 0123, and the preceding experiment were checked again.

The dependency states remain distinct. The finite TO24 fourteen-face boundary
is merged mathematics. PR #235 contains unmerged finite experiments. Research
0090 coverage remains open, so Research 0092 all-fillings closure and
vocabulary promotion remain blocked. Research 0123's
`arithmetic-universality` and `hypothesized-arithmetic-truth` remain Proposed.

## Frozen question and budget

Can a bounded external contract distinguish:

1. retaining the existing A3 target bytes and keeping the proposed authority
   origin external; from
2. creating a distinct proposed target version whose canonical creation bytes
   contain the authority-origin stamp?

The contract must refuse same-digest authority retrofit, changed or missing
parents, receipt transplant, payload tamper, implicit mutation, borrowed
operation/Seal authority and premature native or filler claims.

The frozen domain is finite canonical JSON, SHA-256 byte digests, exact field
sets, natural-number successor ordinals and Boolean guards. The budget allowed
at most three routes, 30 seconds, 100,000 nodes, eighteen cases and one
implementation-correction replay. The retained run used two routes, eighteen
cases, 47 constructed nodes and zero correction replays.

## Proposed word

**genesis-stamped target successor** is Proposed external syntax.

- **Role:** separate immutable retention from a new target-version proposal
  whose creation bytes bind the authority origin.
- **Input:** parent digest, positive ordinal, versioned owner, authority-origin
  envelope digest, creation-only constitutive rule, non-retroactivity guard and
  explicit external-version mode.
- **Output relation:** `FrozenParent` without a successor,
  `ProposedSuccessor` with a deterministic payload and receipt, or one exact
  refusal.
- **Applicability:** the frozen canonical-JSON/SHA-256 domain, owner version
  zero, positive ordinal, `OwnerDeclaredOnlyAtTargetCreation`, true
  non-retroactivity and `ExternalProposedTargetVersion`.
- **Witness:** unchanged parent record, distinct primary and fresh successor
  digests, complete canonical payloads and genesis receipts, exact source pins
  and eighteen matched cases.
- **Counterexamples/refusals:** same-digest retrofit, changed or missing
  parent, missing origin, owner/rule/ordinal/guard drift, implicit mutation,
  borrowed scalar or Seal authority, transplanted receipt, tampered payload
  digest, premature native promotion and premature filler.
- **Expansion/replay:** verify predecessor bytes and pins; choose immutable or
  successor branch; validate every successor field; serialize the complete
  payload; derive its digest; bind parent, successor, origin and payload in the
  receipt; replay all guards with `timeout 30s python3 run.py`.
- **Residual:** no native target successor, authority, admission, discharge,
  equality, higher cell or filler; no Research 0090 coverage or Research 0092
  promotion; no evidence for either Research 0123 word.

## Result

Status: `PassedBoundedGenesisStampedTargetSuccessor`.

The immutable branch returns `FrozenParent/ExternalProposalRetained`; the
parent digest is unchanged and there is no successor digest. The successor
branch returns `ProposedSuccessor/GenesisStampedExternalSyntax` with:

- primary successor digest:
  `0dfab6394036aedce6f9c36712aa0f0df459ee5d1222d552f2a55a1957038815`;
- primary genesis-receipt digest:
  `b2cd1470b86b26e708c95e36777829579ad154adcdec61e1a057fa6c5286178f`;
- fresh-parent reuse successor digest:
  `be13af104c4e68a3a7301aa7260bd4e5d2d3ce29caf4850e6d0f911f22cc8a47`.

The primary successor differs from the parent. The fresh instance produces a
different successor and validates under the same constructor. These are
deterministic external digests, not cryptographic collision or security
theorems and not native Adva object identities.

The same-digest retrofit is refused as
`Refused/SameDigestAuthorityRetrofit`. A primary receipt attached to the fresh
parent is refused as `Refused/GenesisReceiptTransplant`. Borrowing either the
scalar operation registry or witness/Seal surface is refused as
`Refused/CrossScopeAuthorityBorrow`. Every declared case matched.

## Finite comparison

The parent-owner projection is 151 bytes. It cannot record which branch was
chosen, creation-time authority origin, ordinal, non-retroactivity, payload
binding or receipt provenance. Thirteen cases beyond the primary successor
collide with it in this suite.

The complete two-branch primary record is 2,256 bytes, a 2,105-byte formation
increase. It distinguishes the frozen cases, but this finite distinction is
not a general expressivity, minimality, efficiency, authority or security
theorem. Word formation and validation costs are charged below.

## Measured cost

| Component | Retained cost |
|---|---:|
| predecessor byte verification | 367,874 ns |
| source-pin validation | 1,562 ns |
| immutable branch formation | 912 ns |
| primary successor formation | 173,070 ns |
| fresh reuse formation and validation | 128,913 ns |
| eighteen-case validation | 282,665 ns |
| whole run before serialization | 1,077,190 ns |
| serialization | 514,784 ns |
| serialized outcome | 12,389 bytes |
| measured `ru_maxrss` before serialization | 10,368 KiB |
| implementation-correction replays | 0 |

The execution host lacked `/usr/bin/time`, so no independent external wall-time
or peak-RSS measurement from that program is claimed. The checker records
process `ru_maxrss`; file size is not used as a memory proxy.

## Claim boundary and obligations

This is a finite external syntax/refusal result. It neither mutates the
current target nor registers the proposed successor in Adva. It supplies no
constitutive authority receipt, target-owned registry, admitted constructor,
obligation discharge, semantic equality, 3-cell or M6 filler. Local image
agreement is not used as a filler. Additive-zero and multiplicative-unity
readings remain separately typed and are not exercised here.

The minimum next step is a read-only inventory of whether Adva already has a
native target-version creation boundary capable of consuming the exact payload
and issuing an independently grounded genesis receipt. Absence must remain a
scoped inventory result, not a whole-repository impossibility theorem.

## Replay

```sh
timeout 30s python3 experiments/to24_genesis_stamped_target_successor_20261129/run.py
```

Expected status: `PassedBoundedGenesisStampedTargetSuccessor`.

Authorship: research direction by Mingli Yuan; finite contract, checker,
controls, outcome and report authored by Codex (OpenAI), submitted through
Mingli Yuan's account as an authorized proxy.
