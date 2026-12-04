# Bounded exact-command discharge

Date: 2026-12-04

## Preflight state

This continuation takes the single residual retained by the 2026-12-03
`command-bound execution challenge`: the isolated Rust candidate has not yet
been compiled or executed by its exact Cargo command.

The repository remains pinned to main
`6930599aa6132cdc5ec7165e0d1c8d8d09f3dee9`; draft PR #235 is open, draft,
unmerged and mergeable at predecessor head
`0e2c08da439e7cb9b59ac7d355afc6710b170133`. CI run `47126884502`, publication
boundary run `47126884242`, and machine-dependency run `47126884359` all
completed successfully, but the ordinary CI remains outside the exact-command
challenge.

The finite TO24 boundary remains merged mathematics. PR #235 contains
unmerged experiments. Research 0090 coverage is open; Research 0092
all-fillings closure and vocabulary promotion remain blocked. Research 0123's
`arithmetic-universality` and `hypothesized-arithmetic-truth` remain Proposed.

## Frozen question and budget

Can one path-scoped, one-shot CI job execute the exact retained Cargo command
against immutable candidate commit `07a3808` and return enough evidence to
discharge only that command-level execution obligation?

Three routes are frozen: source/workflow preflight; one remote execution; and
attestation verification with field mutations plus one fresh fixture reuse.
The exact command has a 30-second timeout, the job has a five-minute timeout,
virtual memory is bounded at 512 MiB, retained artifact size is bounded at
1 MiB, the verifier has at most sixteen cases and 100,000 nodes, and one
implementation correction replay is available.

The arithmetic domain is finite counts, nanoseconds, KiB, semantic-version
tuples, booleans, exact strings and SHA-256 syntax. Additive-zero and
multiplicative-unit reasoning are not used.

## Preflight result

The local verifier matched all sixteen declared preflight/fixture cases and
reused the relation on one fresh synthetic challenge. Its primary result is
honestly `UnknownExecution/AttestationAbsent`. The dedicated workflow follows
the repository's existing path-scoped one-shot evidence pattern and checks the
candidate commit, manifest digest, source digest and clean checkout before
execution.

This preflight is not the research success. The next state depends on exactly
one dedicated remote execution. Its output must be retained even on failure.

## Candidate word

`exact-command discharge receipt` is only a candidate until real evidence is
available. Its intended boundary is:

- input: a command-bound challenge and field-complete runner evidence;
- output: `ExactCommandDischarged/Passed`, `UnknownExecution`, or one typed
  refusal;
- applicability: one immutable, bounded command with a fixed expected finite
  result and execution-only scope;
- refusal: missing evidence, coordinate/toolchain/checkout/exit/test/digest/
  budget/memory/scope drift;
- expansion: verify pins, execute the literal command once, retain separate
  stdout/stderr and host cost, form the attestation, then replay the verifier;
- residual: no native integration, issuer, target receipt, registration,
  Research 0090 coverage, Research 0092 promotion, arithmetic universality,
  hypothesized arithmetic truth or M6 filler follows.

## Preflight replay

```sh
timeout 30s python3 experiments/to24_exact_command_discharge_20261204/verify.py
```

Expected before the artifact is retained:
`UnknownExecution/AttestationAbsent`.

Exact remote command:

```sh
timeout 30s cargo test --manifest-path experiments/to24_issuer_deferred_inert_intake_20261202/Cargo.toml
```

Authorship: research direction by Mingli Yuan; contract, workflow, checker,
controls and report authored by Codex (OpenAI), submitted through Mingli
Yuan's account as an authorized proxy.
