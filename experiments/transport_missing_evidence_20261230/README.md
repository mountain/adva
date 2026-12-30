# Resume a receipt comparison without guessing its missing evidence

Unmerged external receiver prototype for 0118. No new vocabulary or native
verifier replay. The [12-29 audit](../transport_receipt_overlap_20261229/README.md)
showed that two matching receipt coordinates can refer to the same evidence.
This experiment changes availability while keeping the coefficient question
fixed. Its [contract](contract.json) was frozen before execution.

The fixture harness reads the pinned first-party archive to extract two
detached receipts. The receiver takes only the packet and an explicit
optional bytes argument. It never fetches or implicitly opens the archive
on the missing branch. This is an interface boundary in one process, not
operating-system isolation or an external archive discovery test.

| Fixture | Attachment / control | Receiver result |
| --- | --- | --- |
| B, ax | absent | Unknown/MissingArchive |
| B, ax | original bytes plus a space | ArchivePinMismatch |
| B, ax | exact bytes | ScopedCoefficientChecked (1) |
| C, abx | absent | Unknown/MissingArchive |
| C, abx | exact bytes | ScopedCoefficientChecked (1) |
| C, abx | exact bytes, changed direct map coordinate in submitted receipt | ReceiptArchiveMismatch |

The two missing results retain the original query, scope/occurrence/certificate
coordinate, required commit/path/SHA-256 and requested body paths, not a
coefficient. For each fixture the packet stays unchanged from missing to
success. A matching address is not a polynomial. Even with the right
archive, the full submitted receipts must match the selected records before
the inherited audit independently expands the stored before/after ASTs.
The reports preserve the original reopened status; a coefficient
observation is not closure authorization or a refutation of the challenge.

## Reproduce

From repository root on Linux with standard-library Python:

```sh
timeout 30s python3 experiments/transport_missing_evidence_20261230/run.py > /tmp/adva-missing-evidence.json
cmp /tmp/adva-missing-evidence.json experiments/transport_missing_evidence_20261230/evidence.json
```

[Evidence](evidence.json) retains exact receipt packets, attachment digest
or absence, and outputs. The changed attachment is exactly the original
archive followed by a single ASCII space. [Costs](cost.json) separate
intake, construction, each call, verification and serialization; C reuse is
a subtotal of two calls, not extra time. One route, six calls, no search
nodes or corrections. RSS is measured process peak, not file size.
Authoring, network, output writes and persistence are not timed.

## Status and use

Main remained `6930599aa6132cdc5ec7165e0d1c8d8d09f3dee9`; #232/#234/#235
were open drafts and all eight workflows passed at #235's preceding head
`3f006268061bf9309c05e806db56fb01036fe12b`. PR #123 merged the declarations,
not proofs of either 0123 hypothesis; both words remain Proposed. The
merged 0118 bounded transport is distinct from this unmerged tool run.
We did not verify internal native hashes, seals, authority, unrestricted
gluing, or network liveness. No new mathematical theorem, 0090 completion,
0092 promotion or M6 filler. Additive-zero and multiplicative-unit
judgments and their domains are unchanged and not tested.

Mingli and later reviewers can hand off a missing dependency without
losing the exact question. Jiamin could use the distinction when a
review arrives with references but no supporting record; practical
benefit has not been measured. The bounded sequence ends here. Only
reopen it for a concrete downstream consumer with a different evidence
source or format; the first test should be one actual retrieval followed
by unchanged-question replay, not a further toy enumeration.

Project-original under Unknown v0.3. Authored by Codex (OpenAI), submitted
through Mingli Yuan's authorized account proxy; not his review or endorsement.
