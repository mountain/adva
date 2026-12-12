# Bounded exact-command discharge

Date: 2026-12-04

## Result

The retained 2026-12-03 command-level residual is discharged at exactly its
declared scope. On immutable candidate commit
`07a380877336a743747686381342e634caa5e4cd`, GitHub Actions run
[`47359838970`](https://github.com/mountain/adva/actions/runs/47359838970)
executed the literal command

```sh
timeout 30s cargo test --manifest-path experiments/to24_issuer_deferred_inert_intake_20261202/Cargo.toml
```

and returned exit code 0 with 14 passed and 0 failed tests. Wall time was
12,318,572,983 ns and maximum resident set size was 264,284 KiB. Rust and
Cargo were 1.100.1. The source, manifest, commit and clean-checkout controls
matched their frozen coordinates. Artifact `15853472786` has digest
`sha256:95662a4421a9ce8b0f0745faf5b97fa2f1101979cf8d06dae9fc2bb42f7ae124`.

The finite verifier matched all sixteen cases, including the actual
attestation, thirteen field/scope controls, absent evidence and one fresh
synthetic challenge reuse. Its result is
`PassedBoundedExactCommandDischarge`; the direct relation result is
`ExactCommandDischarged/Passed`.

## Frozen question, domain and budget

The question was whether one path-scoped job could execute the exact retained
Cargo command against an immutable commit and return enough evidence to
discharge only that execution obligation. Three routes were frozen:
source/workflow preflight, one remote execution and attestation verification.
The command timeout was 30 seconds, the job limit five minutes, retained
artifact limit 1 MiB, verifier limit sixteen cases and 100,000 nodes, with at
most one implementation correction replay.

The arithmetic domain is nonnegative counts, nanoseconds, KiB,
semantic-version tuples, booleans, exact strings and SHA-256 syntax. No
additive-zero or multiplicative-unit identification is used.

## One correction replay

Initial run [`47359324035`](https://github.com/mountain/adva/actions/runs/47359324035)
failed before candidate tests started. The wrapper had imposed
`ulimit -v 524288`; four linker processes aborted with `Resource temporarily
unavailable`. Exit code was 101, wall time 8,392,423,297 ns and measured peak
RSS 123,120 KiB. This was classified
`Refused/WrapperChangedExecutionSemantics`, not a candidate counterexample.

The only permitted correction removed that virtual-address-space restriction
while retaining the literal command, timeout, host-cost measurement and
512 MiB RSS acceptance check. The correction replay then passed. No further
execution was requested; the workflow is retained for manual replay only.

## Proposed word

`exact-command discharge receipt` remains **Proposed**.

- Role: retain the checked transition from one immutable command challenge to
  one environment-bound execution result without promoting generic CI green.
- Input: a command-bound challenge plus a field-complete runner attestation.
- Output relation: `ExactCommandDischarged/Passed`, `UnknownExecution`, or one
  exact refusal.
- Applicability: one bounded command whose subject bytes, environment floor,
  expected finite result and scope are fixed before execution.
- Witness: the dedicated runner evidence, sixteen matched cases and one fresh
  fixture reuse.
- Counterexample/refusal: missing evidence remains Unknown; coordinate,
  environment, checkout, exit, test-count, digest, budget, memory or scope
  drift is refused.
- Expansion/replay: verify immutable pins; execute the literal command once;
  retain separate stdout/stderr and host cost; form the attestation; validate
  every coordinate and scope with `timeout 30s python3 verify.py`.
- Residual: runner identity is GitHub-hosted but not independently
  cryptographically authenticated here. The receipt grants no native
  integration, issuer authority, target-protocol receipt, registration,
  Research 0090 coverage, Research 0092 promotion, arithmetic universality,
  hypothesized arithmetic truth or M6 filler.

Against the 25-byte generic `{"conclusion":"success"}` projection, the
755-byte typed receipt costs 730 additional bytes and separates fourteen
finite controls that the generic projection collapses. This is only a finite
distinction; no general expressivity, minimality, security, performance or
social-trust theorem is claimed.

## Status boundaries and costs

The finite TO24 boundary remains merged mathematics. PR #235 remains draft,
open and unmerged; this record and the issuer-deferred experiment are
unmerged finite tool evidence. Research 0090 coverage remains open, so
Research 0092 all-fillings closure and vocabulary promotion remain blocked.
Research 0123's `arithmetic-universality` and
`hypothesized-arithmetic-truth` remain Proposed.

The successful remote execution used 9.98 user CPU seconds, 2.03 system CPU
seconds, 12.30 wall seconds and 264,284 KiB peak RSS. The verifier constructed
71 recorded nodes, checked 16 cases in 62,504 ns, reused the relation in
11,397 ns, serialized 5,514 bytes and peaked at 9,984 KiB locally. Network and
GitHub runner provisioning costs were not measured. One implementation
correction replay was consumed.

## Replay

```sh
timeout 30s python3 experiments/to24_exact_command_discharge_20261204/verify.py
```

Expected result: `PassedBoundedExactCommandDischarge` with sixteen matched
cases.

Authorship: research direction by Mingli Yuan; contract, workflow, checker,
controls and report authored by Codex (OpenAI), submitted through Mingli
Yuan's account as an authorized proxy.
