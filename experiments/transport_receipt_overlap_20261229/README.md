# What an 0118 receipt can recover at a shared boundary

Status: unmerged external audit of one merged finite transport archive.
No new word and no native verifier replay.

The 12-28 gluing experiment separated coverage from overlap agreement.
This run asks a narrower question on actual 0118 evidence: can the saved
receipts take a reviewer back to one original judgment at the shared
coordinate? The [contract](contract.json) freezes the exact main archive,
two cases and one detached receipt-coordinate control before execution.

At B, the target of A-to-B and the source of B-to-C carry the same scope,
occurrence and certificate digest. Neither bare receipt stores the two
polynomials. Both point to the **same** archived B record. A read-only
Python expansion of its before and after ASTs gives coefficient 1 at
`a*x`, also 1 in the stored normal form. The receipts are two references,
not two independent confirmations. The explicit JSON pointers are fixture
bindings, not a general digest resolver. We pin the entire input by SHA-256
for integrity; we do not recompute its internal native hashes or seals.

At C, the staged and direct receipts retain different map coordinates
even though they agree on scope, occurrence and certificate digest.
The same audit reads `a*b*x` as 1 on both paths, in both original
expressions and each saved normal form. A detached B receipt whose source
occurrence alone is changed is refused even though the certificate digest
is unchanged. No actual receipt was modified. Both audited scopes stay
reopened in the original archive; agreement is not approval to reclose,
nor does challenge prove falsity.

## Replay

From the repository root on Linux with standard-library Python:

```sh
timeout 30s python3 experiments/transport_receipt_overlap_20261229/run.py > /tmp/adva-receipt-overlap.json
cmp /tmp/adva-receipt-overlap.json experiments/transport_receipt_overlap_20261229/evidence.json
```

[Exact outputs](evidence.json) record the pointers, coefficients and
refusal. [Costs](cost.json) are separate. One route, three fixed cases,
no search, no Rust or correction replay. Intake includes file read, pin
check and JSON construction; no separate parse timer. Authoring, network,
output writes and persistence were not measured. RSS is process peak,
not file size.

## Status and handoff

On 2026-12-29 main was `6930599aa6132cdc5ec7165e0d1c8d8d09f3dee9`.
PRs #232, #234 and #235 were open; all eight workflows on preceding #235
head `36e8afcba43f6ab896273626c9e7a8d8fe0dd238` passed. 0118's original
native result is merged finite evidence for the commutative integer
polynomial fragment; this unmerged projection audit is not a mathematical
extension of it. It checks neither additive-zero nor multiplicative-unit
residuals, their domains or nonzero obligations. It neither completes 0090
coverage nor promotes 0092 or builds an M6 filler. 0123's arithmetic
universality and hypothesized arithmetic truth remain Proposed.

For Mingli and later reviewers, preserve the coordinate, pointer to the
raw record, and route separately when handing off a comparison. For
Jiamin this could help distinguish two readings from two references to
one reading; no practical benefit was measured. Next, only with a concrete
target, test one receiver given the two receipts but no archive: it should
return a missing-evidence residual rather than claiming the coefficient.
Do not rerun the archived native campaign just to restate this audit.

Project-original under Unknown v0.3. Authored by Codex (OpenAI), submitted
through Mingli Yuan's authorized account proxy; not his review or endorsement.
