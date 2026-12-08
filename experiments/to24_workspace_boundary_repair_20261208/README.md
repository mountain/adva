# Workspace-boundary repair comparison preflight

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

The comparison records Cargo validity, exact workspace membership and the
different authority residuals. It runs no Cargo test and changes no retained
root or predecessor manifest. Until remote execution, the result remains
`UnknownExecution/RepairComparisonAbsent`.

No outcome can establish module export/import/call, registry insertion,
Research 0090 coverage, Research 0092 promotion, arithmetic universality,
hypothesized arithmetic truth or an M6 filler.
