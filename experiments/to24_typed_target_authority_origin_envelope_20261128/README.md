# Bounded typed target-authority origin envelope

Date: 2026-11-28

## Dependency snapshot

- `mountain/adva` main: `6930599aa6132cdc5ec7165e0d1c8d8d09f3dee9`
- continuation: open draft PR #235, predecessor head `6fdf69c0b1fa46320205cfdd357e59db90b94b91`
- predecessor word: `scoped constructor authority gap`
- predecessor run SHA-256: `c3ed14df4c370a0a86ab5f6c49c2d5c11b7bb44b2e6cc47a6f66810847283621`
- predecessor outcome SHA-256: `e2486557793cb0fca0229606195b4cb2916b87c8ff93983e4cca06f783fb06c4`
- pinned A3 target SHA-256: `114c136690b27063a8e7b3da111e699b8fe437cac488122079110d9bd54a275c`

Main and the open draft set are unchanged. PR #235 is open, draft, unmerged
and mergeable. Its predecessor CI, Publication boundary and Machine dependency
continuity workflows all passed.

`AGENTS.md`, the research engineering agenda, claim registry, Research 0090,
0092, 0118, 0121, 0122 and 0123, and the predecessor record were reread before
freezing this run. Research 0090 coverage remains open; Research 0092
all-fillings closure and vocabulary promotion remain blocked. Research 0123's
`arithmetic-universality` and `hypothesized-arithmetic-truth` remain Proposed.

The finite TO24 fourteen-face boundary remains merged mathematics. The signed
face-sweep receipt and its typed continuations on PR #235 remain unmerged
finite experiments. No claim-registry entry or stable semantic code is changed.

## Frozen question and budget

Can one exact, versioned authority-owner interface distinguish an external
proposal, circular self-authorization, borrowed cross-scope authority, and a
target-constituted owner while retaining admission and discharge receipt
boundaries without granting authority to the current A3 target?

The frozen domain is canonical finite JSON, exact digests, ordered field sets,
finite authority states and Boolean guards. Three authority-origin routes were
checked:

1. external owner proposal without an origin receipt;
2. circular self-issued or borrowed existing authority;
3. a fixture-only positive control with predeclared constitutive authority.

The budget permitted three routes, seventeen cases and 49 planned nodes under
30 seconds and 100,000 candidates or nodes. The run constructed 48 nodes. One
implementation-correction replay was permitted.

## Interface

The proposed envelope is pinned to the exact target and contains:

- versioned owner identity and higher-constructor authority kind;
- authority state and explicit origin basis;
- an optional constitutive receipt;
- a target successor policy requiring parent/child digests and a recognized
  owner receipt;
- exact admission and discharge receipt field sets;
- explicit non-composition guards for the scalar operation registry,
  witness/Seal, claim registry, publication admission and external A3 slot;
- an empty entry list.

The current envelope has state `Proposed`, origin `ExternalProposal`, no
constitutive receipt and no entries.

## Result

Status: `PassedBoundedTypedTargetAuthorityOriginEnvelope`.

Both the primary and fresh checked obligations return:

`UnknownAuthority/NoTargetOriginReceipt`

The retained residual remains:

- `target_authority_issuer`;
- `target_admission_receipt`;
- `obligation_discharge_receipt`.

A self-issued constitutive receipt is refused as
`Refused/CircularAuthorityGenesis`. Borrowing either the builtin scalar
operation registry or arithmetic witness/Seal authority is refused as
`Refused/CrossScopeAuthorityBorrow`. The checker also refuses recognition
without a constitutive receipt, target or owner-version drift, implicit target
mutation, incomplete receipt schemas, an omitted non-composition guard,
premature admission/discharge, semantic equality and filler claims.

The fixture-only control, which begins with an independently predeclared
constitutive authority, checks a complete constitutive -> admission -> discharge
receipt chain. Its status is
`SyntheticControl/RecognizedOwnerLifecycleChecked`. It is a non-vacuity control
for the checker and supplies no Adva authority or A3 successor.

## Proposed vocabulary

### typed target-authority origin envelope

- **Role:** carry one proposed target-authority owner, its exact origin boundary
  and downstream receipt interfaces without letting the proposal authorize
  itself.
- **Input:** one exact target and obligation coordinate, versioned owner,
  authority state, origin basis, optional constitutive receipt, explicit target-
  successor rule, admission/discharge schemas and non-composition guards.
- **Output relation:** `UnknownAuthority` when target-origin recognition is
  absent, a route-specific refusal, or a fixture-only synthetic lifecycle
  control.
- **Applicability:** target, owner version, field sets, receipt schemas,
  successor rule and non-composition surfaces are frozen; recognition requires
  a separately grounded constitutive receipt.
- **Witness:** the complete empty envelope, exact pins, primary and fresh
  residuals, circular and borrowed-origin controls, downstream-prematurity
  refusals and isolated synthetic receipt digests.
- **Counterexample / refusal:** self-issuance is circular; `OperationSpec`,
  arithmetic `Seal`, claim registration, publication admission and an external
  slot cannot be borrowed as A3 target authority.
- **Expansion / replay:** verify source and target pins; validate the envelope;
  inspect origin before recognition; refuse self or cross-scope roots; permit
  downstream receipts only after recognized target-origin provenance; retain
  every residual. Run `timeout 30s python3 run.py`.
- **Residual:** the current envelope is Proposed and empty. It gives no
  constitutive receipt, recognized owner, target successor, admission,
  discharge, equality, higher cell, filler, Research 0090 coverage, Research
  0092 promotion, arithmetic-universality or hypothesized-arithmetic-truth
  evidence.
- **State:** Proposed.

The same unchanged envelope was reused on the fresh obligation and retained the
same Unknown result and three-coordinate residual.

## Finite comparison

The owner-label projection serializes to 235 bytes. The typed primary envelope
record serializes to 1,655 bytes, an added formation cost of 1,420 bytes.
Thirteen cases beyond the primary collide under the owner-label projection.
That projection cannot retain origin basis, recognition state, constitutive
provenance, successor policy, receipt schemas, non-composition guards, entries
or residual authority obligations.

No general expressivity, completeness, minimality, authority or efficiency
theorem is claimed.

## Measured cost and correction

- predecessor verification: 203,658 ns
- source-pin validation: 1,944 ns
- envelope formation: 30,997 ns
- primary evaluation: 6,766 ns
- fresh reuse: 4,474 ns
- synthetic lifecycle control: 990,326 ns
- seventeen-case validation: 321,310 ns
- whole corrected run before serialization: 2,886,837 ns
- serialization: 1,592,200 ns
- serialized outcome: 11,334 bytes
- measured `ru_maxrss` before serialization: 10,624 KiB
- routes / cases / constructed nodes: 3 / 17 / 48
- implementation-correction replays: 1

The first passing output said the current A3 target could carry the proposal.
That exceeded the external-syntax boundary. The sole correction changed it to
the precise statement that the frozen external A3 record can carry a target-
pinned proposal. No input, route, case or decision changed.

Repository-fetch latency was not separately instrumented. The unavailable
external `/usr/bin/time` command was not used; runtime is measured by Python's
monotonic clock and memory by `resource.getrusage`, not inferred from file size.

## Collaboration value and next minimum

For Mingli Yuan, Jiamin Zhao and later human or AI collaborators, the envelope
separates five acts that ordinary words often blur: proposing an owner,
constituting it, recognizing it, admitting a constructor and discharging an
obligation. A sender can preserve a proposed interface without claiming
authority; a receiver can identify a circular or borrowed root and retain the
exact missing origin evidence.

The next minimum is a design fork rather than another admission attempt:

- keep the current external A3 target immutable and leave this envelope
  permanently Proposed; or
- specify a new target version whose creation contract includes an explicit
  constitutive authority rule and parent/child transition receipt from the
  outset.

No existing scalar, witness, claim or publication mechanism should be silently
used to choose that fork. Until such a target-origin rule exists, the correct
status remains Unknown and the constructor registry remains empty.
