# Workspace-membership closure obstruction

Date: 2026-12-07

## Frozen question

Can the tested external bridge become the sole new member of the root Cargo
workspace while its source and the other five native-consumer edges remain
unchanged?

The attempted semantic change had two manifest edits: add the bridge to the
root `members` array and remove the bridge manifest's nested empty `[workspace]`
marker. The bridge source remained byte-identical to the successful 2026-12-06
run (`7513517f8283d1d9c94791b3e411a9ffee15a5f48c214b0ca055ac343a1bcbb0`).

## Remote result

The bounded command

```sh
timeout 30s cargo metadata --no-deps --format-version 1
```

failed before the test command with Cargo exit code 101:

```text
multiple workspace roots found in the same workspace:
  experiments/to24_issuer_deferred_inert_intake_20261202
  repository root
```

The intended test

```sh
timeout 30s cargo test -p adva-external-genesis-bridge-candidate
```

was therefore not run. [Workflow run 47841995377](https://github.com/mountain/adva/actions/runs/47841995377),
job `146707783385`, retains [artifact 16069563692](https://github.com/mountain/adva/actions/runs/47841995377/artifacts/16069563692)
(142 bytes; ZIP SHA-256
`7c2babed8ea49df728ca06c35b2a2e34e47a0bb26c58429e5566860fa60d5a32`).

This is not an implementation-error replay: Cargo exposed an undeclared second
workspace-boundary coordinate in the bridge's direct path dependency. Widening
the patch by removing that dependency's workspace root, excluding it, or making
it another member would violate the frozen one-edge question. The final branch
therefore restores both manifests.

## Proposed word

`workspace-membership closure obstruction` is Proposed. It takes a requested
workspace-member edge plus the path-dependency manifest closure and returns the
nested workspace roots that must change before Cargo can evaluate membership.
It applies only to finite manifest graphs. Its witness is the Cargo error and
the pinned manifests. A dependency closure with no nested workspace root is its
non-obstruction control. Replay uses the metadata command above plus:

```sh
timeout 30s python3 experiments/to24_workspace_membership_edge_20261207/run.py
```

The static checker reused the obstruction on a fresh consumer/dependency pair
and distinguished a flat-dependency control. An exit-code-only record is 32
bytes; the explicit obstruction projection is 225 bytes (+193). This is a
finite diagnostic distinction, not a global expressivity result.

Static costs: three classified cases, zero search candidates, 869,949 ns
formation and validation, 232,029 ns serialization, 2,402-byte output and
10,752 KiB process peak RSS. `/usr/bin/time` was unavailable locally; the
script's `resource.getrusage` supplies the stated RSS. Remote metadata-specific
peak memory and exact nanoseconds were not retained.

Residual: workspace membership and the eight root-selected tests remain
Unknown. No module export/import/call, registry insertion, issuer, Research
0090 coverage, Research 0092 promotion, arithmetic-universality,
hypothesized-arithmetic-truth or M6 filler follows.
