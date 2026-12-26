# Workspace-boundary repair comparison

Date: 2026-12-08

The 2026-12-07 one-edge attempt found that the bridge cannot become a root
workspace member while its direct path dependency remains a nested workspace
root. This round freezes exactly two explicit second-coordinate repairs:

1. `promote`: make both bridge and issuer-deferred candidate root members;
2. `exclude`: make only the bridge a member, flatten the dependency manifest,
   and explicitly exclude that dependency from root membership.

Each variant is constructed from the same pinned branch commit in an isolated
temporary worktree. Each runs exactly:

```sh
timeout 30s cargo metadata --no-deps --format-version 1
```

Remote run 48087166168 completed successfully. Both repairs returned exit 0,
parsed against the intended root, and produced empty stderr:

| repair | bridge member | dependency member | packages | wall time | peak RSS |
| --- | ---: | ---: | ---: | ---: | ---: |
| `promote` | yes | yes | 7 | 863,598,571 ns | 29,240 KiB |
| `exclude` | yes | no | 6 | 29,929,533 ns | 29,288 KiB |

The result is therefore
`BothRepairsMetadataValid/DifferentDependencyMembership`. The experiment did
not select between the alternatives: both discharge the observed Cargo
metadata obstruction, while `promote` expands root membership to the direct
dependency and `exclude` does not. The retained comparison is 523 bytes versus
35 bytes for exit codes alone, an explicit 488-byte cost for preserving the
authority distinction.

The comparison ran no Cargo test and changed no retained root or predecessor
manifest. The two repaired manifests existed only in temporary worktrees.

No outcome can establish module export/import/call, registry insertion,
Research 0090 coverage, Research 0092 promotion, arithmetic universality,
hypothesized arithmetic truth or an M6 filler.

## Replay

The manual-only workflow `.github/workflows/to24-workspace-boundary-repair.yml`
checks out the pinned preflight, constructs both isolated variants, executes
the exact command above once per variant, and serializes the typed outcome.
See `attestation.json` for the run, job and artifact identifiers and
`outcome.json` for the complete measured record.
