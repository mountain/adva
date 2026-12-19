# Promoted workspace package shards

Date: 2026-12-13

The preceding exact-target sharding retained the promoted-and-formatted
workspace candidate and proved that the two witness integration selector sets
were disjoint and complete. Four bounded commands passed 197 tests with no
failures, but the single six-package non-witness command reached its fixed
30-second wall limit during cold compilation before executing a test. The 106
unexecuted tests left the integration status Unknown.

This continuation freezes the same candidate, selectors and expected 303-test
union. It changes only the schedule of route 1:

1. the four core packages, the external bridge package, the Python package and
   the witness lib/bin units are four independently bounded commands;
2. the first eleven witness integration targets remain unchanged; and
3. the remaining eleven integration targets and witness docs remain unchanged.

The three non-witness package sets must be pairwise disjoint and their union
must equal exactly the same six packages selected by the predecessor. The two
integration-target sets retain their previous exact inventory proof. One
separately bounded `cargo fetch --locked` formation step remains outside the
test windows. Every Cargo test command is wrapped by `timeout 30s`, and
acceptance still requires exactly 303 passed and zero failed tests.

Replay in an isolated worktree:

```sh
python3 experiments/to24_promote_package_shards_20261213/run.py \
  --repo /path/to/worktree --output /path/to/evidence
```

This is engineering integration evidence, not a theorem or a learned word.
Even a passing result cannot create a native consumer call, grant issuer
authority, discharge Research 0090 coverage, promote Research 0092, support
`arithmetic-universality` or `hypothesized-arithmetic-truth`, or produce an M6
filler. The three predecessor executions and their costs remain part of the
lineage; this run does not reset them.

Authorship: research direction by Mingli Yuan; bounded contract, runner and
record authored by Codex (OpenAI), submitted through Mingli Yuan's account as
an authorized proxy. Account transport is not endorsement, review, or a
correctness claim.

## Observed bounded result

[Run 49121207168](https://github.com/mountain/adva/actions/runs/49121207168)
returned `PromotePackageShardedIntegrationPassed/Exact303Union`. The exact
seven-package workspace and all twenty-two witness integration targets matched
the frozen inventory. The three non-witness package selectors were disjoint and
covered exactly the same six packages as the predecessor; the two integration
target halves were also disjoint and complete.

All seven test commands exited zero within their independent 30-second bounds:

| Command group | Passed | Wall time (ns) |
| --- | ---: | ---: |
| four core packages | 98 | 13,919,196,499 |
| external bridge package | 8 | 19,967,852,199 |
| Python package | 0 | 6,280,022,602 |
| witness lib/bin units | 31 | 6,265,603,328 |
| first eleven witness integration targets | 73 | 3,940,634,978 |
| remaining eleven witness integration targets | 93 | 8,180,134,305 |
| witness docs | 0 | 1,088,285,350 |

The receipts sum to exactly 303 passed and zero failed tests. Dependency fetch
took 1,367,247,454 ns, total formation took 2,547,379,307 ns, serialization
took 106,911 ns, and peak child-process RSS was 1,084,472 KiB. The run used one
candidate, three substantive routes, seven test commands and zero correction
replays. Its artifact is 30,114 bytes with ZIP SHA-256
`619e57dba6bbfd7a41723fbc26b48bf836ba6d41af0cdfcd2b3cb267e77b78b2`;
the 15,376-byte outcome has SHA-256
`e968c80651a42874378013927e9edc9ec3dd56f3fb73990358850d832e2af559`.

Because this new schedule executes the exact previously retained candidate and
meets the unchanged 303/0 acceptance condition, the six retained integration
files are applied to this isolated branch. This closes only the bounded
workspace-integration residual. It does not add a native consumer call or
issuer authority, and it leaves Research 0090 global coverage, Research 0092
promotion, arithmetic universality, hypothesized arithmetic truth and M6
filling open.
