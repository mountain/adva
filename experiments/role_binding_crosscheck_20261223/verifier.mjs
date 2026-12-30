#!/usr/bin/env node
import crypto from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const EXPECTED_ORDER = ["reference-retrieval", "pinned-native-workflow"];
const now = () => process.hrtime.bigint();
const elapsed = (start) => Number(now() - start);
const sha256 = (bytes) => crypto.createHash("sha256").update(bytes).digest("hex");

function deepSort(value) {
  if (Array.isArray(value)) return value.map(deepSort);
  if (value !== null && typeof value === "object") {
    return Object.fromEntries(Object.keys(value).sort().map((key) => [key, deepSort(value[key])]));
  }
  return value;
}

const stableBytes = (value) => Buffer.from(JSON.stringify(deepSort(value)));
const clone = (value) => structuredClone(value);

function at(value, keys) {
  let cursor = value;
  for (const key of keys) {
    if (cursor === null || typeof cursor !== "object" || !(key in cursor)) throw new Error(`missing:${key}`);
    cursor = cursor[key];
  }
  return cursor;
}

function typeOk(value, declared) {
  if (declared === "string") return typeof value === "string";
  if (declared === "natural") return Number.isInteger(value) && value >= 0;
  return false;
}

function bindingDigest(binding) {
  const body = clone(binding);
  delete body.binding_sha256;
  return sha256(stableBytes(body));
}

function mutateBinding(binding, change) {
  const changed = clone(binding);
  change(changed);
  changed.binding_sha256 = bindingDigest(changed);
  return changed;
}

function evaluate(binding, referenceRaw, nativeRaw, proposedContext = null) {
  if (binding.single_object_identity !== false) return { status: "Refused/PrematureSingleObjectIdentity" };
  if (JSON.stringify(binding.source_order) !== JSON.stringify(EXPECTED_ORDER)) return { status: "Refused/RoleOrderMismatch" };
  if (!Array.isArray(binding.sources) || JSON.stringify(binding.sources.map((x) => x.role)) !== JSON.stringify(EXPECTED_ORDER)) {
    return { status: "Refused/RoleOrderMismatch" };
  }
  const raws = [referenceRaw, nativeRaw];
  const values = [];
  for (let index = 0; index < binding.sources.length; index += 1) {
    const source = binding.sources[index];
    if (sha256(raws[index]) !== source.raw_sha256) return { status: "Refused/SourceDigestMismatch", role: source.role };
    let value;
    try {
      value = JSON.parse(raws[index].toString("utf8"));
    } catch {
      return { status: "Refused/SourceJsonInvalid", role: source.role };
    }
    if (value.schema !== source.expected_schema) return { status: "Refused/SourceSchemaMismatch", role: source.role };
    values.push(value);
  }
  if (binding.binding_sha256 !== bindingDigest(binding)) return { status: "Refused/BindingDigestMismatch" };
  const joined = {};
  for (const coordinate of binding.join_coordinates ?? []) {
    let left;
    let right;
    try {
      left = at(values[0], coordinate.left_path);
    } catch {
      return { status: "Refused/ExtractionPathMissing", coordinate: coordinate.name, side: "left" };
    }
    try {
      right = at(values[1], coordinate.right_path);
    } catch {
      return { status: "Refused/ExtractionPathMissing", coordinate: coordinate.name, side: "right" };
    }
    if (!typeOk(left, coordinate.type) || !typeOk(right, coordinate.type)) {
      return { status: "Refused/CoordinateTypeMismatch", coordinate: coordinate.name };
    }
    if (left !== right) return { status: "Refused/JoinCoordinateMismatch", coordinate: coordinate.name };
    joined[coordinate.name] = left;
  }
  const byRole = Object.fromEntries(EXPECTED_ORDER.map((role, index) => [role, values[index]]));
  const judgments = [];
  for (const judgment of binding.side_judgments ?? []) {
    let value;
    try {
      value = at(byRole[judgment.role], judgment.path);
    } catch {
      return { status: "Refused/SideJudgmentMissing", judgment: judgment.name };
    }
    if (!typeOk(value, judgment.type)) return { status: "Refused/SideJudgmentTypeMismatch", judgment: judgment.name };
    judgments.push({ role: judgment.role, name: judgment.name, value });
  }
  if (proposedContext !== null) {
    for (const [name, value] of Object.entries(joined)) {
      if (proposedContext[name] !== value) return { status: "Refused/CompositeJoinContextDrift", coordinate: name };
    }
    if (Object.keys(proposedContext).sort().join("\n") !== Object.keys(joined).sort().join("\n")) {
      return { status: "Refused/CompositeJoinContextCoordinateSetMismatch" };
    }
  }
  return {
    status: "CompositeSourceBound/NoSingleObjectIdentity",
    binding_sha256: binding.binding_sha256,
    joined_context: joined,
    side_judgments: judgments,
    single_object_identity: false,
  };
}

const started = now();
const referenceRaw = fs.readFileSync(path.join(HERE, "source-reference-receipt.json"));
const nativeRaw = fs.readFileSync(path.join(HERE, "source-native-evidence.json"));
const bindingRaw = fs.readFileSync(path.join(HERE, "binding.json"));
const binding = JSON.parse(bindingRaw.toString("utf8"));
const inputReadParseNs = elapsed(started);

const primaryStarted = now();
const primary = evaluate(binding, referenceRaw, nativeRaw);
const primaryEvaluationNs = elapsed(primaryStarted);
if (primary.status !== "CompositeSourceBound/NoSingleObjectIdentity") throw new Error(`primary:${primary.status}`);
const context = primary.joined_context;

const oldCasesStarted = now();
const fixtureContext = { ...context, fixture_sha256: "0".repeat(64) };
const reversedBinding = mutateBinding(binding, (value) => {
  value.source_order.reverse();
  value.sources.reverse();
});
const extractionBinding = mutateBinding(binding, (value) => {
  value.join_coordinates[4].right_path = ["fixture", "sha257"];
});
const identityBinding = mutateBinding(binding, (value) => {
  value.single_object_identity = true;
});
const cases = [
  { name: "exact", result: primary },
  { name: "fresh-context-drift", result: evaluate(binding, referenceRaw, nativeRaw, fixtureContext) },
  { name: "role-reversal", result: evaluate(reversedBinding, referenceRaw, nativeRaw) },
  { name: "source-byte-drift", result: evaluate(binding, referenceRaw, Buffer.concat([nativeRaw, Buffer.from(" ")])) },
  { name: "extraction-path-drift", result: evaluate(extractionBinding, referenceRaw, nativeRaw) },
  { name: "premature-single-object-identity", result: evaluate(identityBinding, referenceRaw, nativeRaw) },
];
const archivedSixEvaluationNs = elapsed(oldCasesStarted);

const freshStarted = now();
const budgetContext = { ...context, byte_budget: context.byte_budget - 1 };
const fresh = { name: "fresh-byte-budget-context-drift", result: evaluate(binding, referenceRaw, nativeRaw, budgetContext) };
const freshReuseNs = elapsed(freshStarted);
cases.push(fresh);

const expected = {
  exact: ["CompositeSourceBound/NoSingleObjectIdentity", null, null],
  "fresh-context-drift": ["Refused/CompositeJoinContextDrift", "fixture_sha256", null],
  "role-reversal": ["Refused/RoleOrderMismatch", null, null],
  "source-byte-drift": ["Refused/SourceDigestMismatch", null, "pinned-native-workflow"],
  "extraction-path-drift": ["Refused/ExtractionPathMissing", "fixture_sha256", null],
  "premature-single-object-identity": ["Refused/PrematureSingleObjectIdentity", null, null],
  "fresh-byte-budget-context-drift": ["Refused/CompositeJoinContextDrift", "byte_budget", null],
};
for (const item of cases) {
  const observed = [item.result.status, item.result.coordinate ?? null, item.result.role ?? null];
  if (JSON.stringify(observed) !== JSON.stringify(expected[item.name])) throw new Error(`case:${item.name}:${JSON.stringify(observed)}`);
}

const result = {
  schema: "adva.research.role-binding-node-replay.v0",
  status: "IndependentNodeReplayPassed",
  input_sha256: {
    reference: sha256(referenceRaw),
    native: sha256(nativeRaw),
    binding: sha256(bindingRaw),
  },
  binding_sha256: binding.binding_sha256,
  cases,
  cost: {
    input_read_parse_ns: inputReadParseNs,
    primary_evaluation_ns: primaryEvaluationNs,
    archived_six_evaluation_ns: archivedSixEvaluationNs,
    fresh_reuse_ns: freshReuseNs,
    semantic_cases: cases.length,
    search_candidates_or_nodes: 0,
    serialization_ns: 0,
    peak_rss_kib_process_linux: process.resourceUsage().maxRSS,
    total_ns_before_stdout_serialization: elapsed(started),
  },
  boundary: {
    imports_python_evaluator: false,
    native_authority: false,
    mathematical_theorem: false,
  },
};
const serializationStarted = now();
JSON.stringify(result);
result.cost.serialization_ns = elapsed(serializationStarted);
process.stdout.write(`${JSON.stringify(result)}\n`);
