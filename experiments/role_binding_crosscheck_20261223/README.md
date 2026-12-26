# Role-binding crosscheck receipt

Status: bounded finite cross-language replay passed after one recorded input-copy correction; vocabulary Proposed.

## Frozen question and repository state

On 2026-12-23, merged `main` remained
`6930599aa6132cdc5ec7165e0d1c8d8d09f3dee9`. Draft PRs 235, 234 and 232
remained open. All eight workflows on the preceding PR 235 head
`1dfd9312763bdaf3a83b8a4bca414f7068994cd5` completed successfully.
`AGENTS.md`, the research agenda, claims registry and Research 0123 retained
their preceding blob identities.

The predecessor constructed one external role-bound composite source from the
two exact PR 234 historical-acceptance files. It passed six cases but used one
Python implementation. Its smallest residual asked for an independent checker
that consumes only the source bytes and binding and does not import the Python
evaluator.

This run asks whether a zero-dependency Node checker can reproduce the six
archived classifications and reuse the relation on one new `byte_budget`
context drift. It does not search for another pair, rerun Rust, grant native
authority or change either historical judgment.

The exact objects, types, quantifier, arithmetic domain, candidate grammar,
evaluation conditions, pins and budget were frozen in
[`contract.json`](contract.json) before execution. One route, one Node child,
seven semantic cases, one comparison-only control, zero search nodes, a
30-second outer limit and one correction replay were permitted.

## Implementations and inputs

[`verifier.mjs`](verifier.mjs) is a separately authored Node 24.24.0 checker
using only Node standard-library modules. It does not import, execute or
translate the predecessor Python evaluator. It independently implements raw
SHA-256 checking, schema checking, stable binding-digest checking, ordered
roles, typed extraction paths, shared-coordinate equality, side-judgment
retention and proposed-context comparison.

[`run.py`](run.py) is only the supervisor and comparison layer: it checks exact
input and verifier digests, launches Node once, compares the six named result
tuples `(status, coordinate, role, side)`, and writes the receipt. The copied
source, binding and parent outcome files retain the exact predecessor hashes.

## Recorded correction

The first launch stopped during supervisor preflight, before Node or any
semantic case ran. The repository-copy preparation had appended one extra
trailing newline to each of the four pinned JSON copies, so all four raw hashes
correctly failed.

The single permitted correction deleted exactly those four appended newlines.
The checker source, contract classifications, binding and original source
contents were unchanged. The one replay then passed. Exact failed and retained
stdout/stderr, observed hashes and the correction boundary are in
[`execution.json`](execution.json). No further replay was attempted.

## Result

`PassedBoundedRoleBindingCrosscheck`.

The independently produced [`node-receipt.json`](node-receipt.json) returns
`IndependentNodeReplayPassed`. All six archived classifications agree:

| instance | independent Node result |
| --- | --- |
| exact | `CompositeSourceBound/NoSingleObjectIdentity` |
| fixture-digest context drift | `Refused/CompositeJoinContextDrift` at `fixture_sha256` |
| role reversal | `Refused/RoleOrderMismatch` |
| source-byte drift | `Refused/SourceDigestMismatch` for `pinned-native-workflow` |
| extraction-path drift | `Refused/ExtractionPathMissing` at `fixture_sha256` |
| premature single-object identity | `Refused/PrematureSingleObjectIdentity` |

The crosscheck result is
`IndependentReplayAgreement/NoNativeAuthority`, not a theorem or authority
transfer.

Fresh reuse changes only the proposed context's `byte_budget` from 65,536 to
65,535. Node returns `Refused/CompositeJoinContextDrift` at `byte_budget`.
This is a new context instance over the same sources and binding, not a new
independent source pair.

The comparison-only counterexample replaces the archived role-reversal refusal
with the exact positive status. The coarse binding/status projection remains
unchanged, while the crosscheck returns
`UnknownCrosscheck/ClassificationDivergence` naming `role-reversal`.

## Proposed word

**role-binding crosscheck receipt** (`Proposed`)

- **Role:** retain agreement or exact divergence between an archived
  composite-binding result and a separately implemented replay, without
  granting either implementation native or mathematical authority.
- **Input:** exact raw sources, role-bound binding, archived result, pinned
  independent verifier source and finite case correspondence.
- **Output:** `IndependentReplayAgreement/NoNativeAuthority`,
  `UnknownCrosscheck/ClassificationDivergence` with case names, or
  `InvalidCrosscheckEvidence` for malformed/unpinned representations.
- **Applicability:** every input and verifier matches its digest; the second
  checker imports no predecessor evaluator; case names are complete; each
  classification exposes status, coordinate, role and side.
- **Witness:** six Python-archived classifications agree with the distinct Node
  implementation on exact bytes.
- **Fresh reuse:** a new `byte_budget` context drift is refused at that exact
  coordinate.
- **Counterexample/refusal boundary:** changing only the archived
  role-reversal classification is detected as divergence. Unpinned bytes,
  invalid JSON/schema/binding digest, malformed/duplicate/absent cases or a
  missing second result are invalid evidence. A well-formed disagreement is
  Unknown, not Refused.
- **Expansion/replay:** hash every input and verifier; execute the second
  checker once; compare `(status, coordinate, role, side)` for every declared
  case; preserve the fresh instance separately; emit agreement only when all
  fields match.
- **Residual:** both implementations share the written contract, fixtures,
  SHA-256 library, host and frozen expected cases. Common-mode defects remain
  possible. This is not independent human review, authentication, native
  admission, current acceptance, Research 0090 coverage, Research 0092
  promotion, arithmetic evidence or an M6 filler.

## Finite comparison

The coarse single-implementation projection contains only the predecessor
binding digest and overall status: 141 compact bytes. The crosscheck projection
is 539 compact bytes, adding 398 bytes. In the retained control, the coarse
projection cannot see a per-case mutation while the crosscheck identifies the
changed case. This is a finite distinction, not a general expressive-power
theorem or solver-cost reduction claim.

## Costs

Retained corrected run:

| component | measured cost |
| --- | ---: |
| supervisor input validation | 378,266 ns |
| Node child wall time observed by supervisor | 140,446,037 ns |
| supervisor comparison | 97,827 ns |
| supervisor serialization | 213,268 ns |
| supervisor total before final encoding | 141,209,299 ns |
| Node input/read/parse | 390,984 ns |
| Node primary evaluation | 1,621,255 ns |
| Node archived-six evaluation | 1,902,054 ns |
| Node fresh reuse | 332,186 ns |
| Node internal total before stdout serialization | 4,457,575 ns |

There were seven semantic cases, one comparison control, one Node child, zero
search nodes, zero Rust calls and one implementation-correction replay. Node
peak `maxRSS` was 39,108 KiB; Python supervisor `ru_maxrss` was 11,520 KiB.
They are per-process high-water marks, not additive or isolated incremental
memory. Node receipt size is 3,396 bytes. Final amended outcome size is 6,411
bytes with SHA-256
`e92e7964766da8fe9092adb3b12dcd486ff4a19e5932d1c6163f7334209a1727`.
File size is not used as a memory proxy.

Repository discovery, network retrieval, authoring, persistence, physical
energy and human utility were not measured. The retained stdout recorded the
pre-amendment result object's size and digest; `execution.json` explains the
post-run metadata-only correction that counts the replay. Semantic and Node
receipt bytes were not changed.

## Replay

From repository root:

```sh
timeout 30s python3 experiments/role_binding_crosscheck_20261223/run.py
```

This runs exactly one Node child. Timing fields will vary; semantic case tuples,
input pins and refusal coordinates must match.

## Claim boundary and concrete help

No mathematical theorem was added. Research 0123's
`arithmetic-universality` and `hypothesized-arithmetic-truth` remain Proposed.
Research 0090 coverage remains incomplete and Research 0092 promotion remains
blocked. Additive zero and multiplicative unit retain distinct types and are
unused; zero points, inversion, noncommutative order and arithmetic history are
not evaluated. Local image/evidence equality creates no M6 filler.

For Mingli Yuan and later agents, the receipt distinguishes “one checker says
yes” from “two separately implemented finite replays agree”, while retaining
the shared-specification limitation. For Jiamin Zhao, the transferable aid is
an auditable way to keep disagreement visible when two tools interpret the
same multi-record decision. No actual Jiamin task or measured practical benefit
is established.

The next minimum step is not a third implementation. It is to apply the binding
grammar once to a genuinely independent second composite-source instance, or
return Unknown if none exists, without manufacturing synthetic evidence.

Research direction by Mingli Yuan. Independent verifier, supervisor, Proposed
term and record by Codex (OpenAI), submitted through Mingli Yuan's GitHub
account as an authorized proxy. Account transport is not endorsement, review
or correctness.
