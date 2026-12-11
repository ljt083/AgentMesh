"""AgentMesh Schema check (design-time) — syntax + $ref resolution + real Draft-07 instance validation.

WHY THIS EXISTS
  ChatGPT review (comment 7611902129) rejected text-search "ROLE OK"/"COND OK"
  as not being real validation. The user's stated goal: "the goal is not a green
  PASS report, but ensuring bad inputs actually fail." This script therefore
  runs REAL instance validation with a self-contained Draft-07 subset evaluator
  (no external libs — jsonschema is not installed and Phase 0 adds no toolchain).

WHAT THIS CHECKS
  1. JSON syntax of every *.json schema in schemas/.
  2. Every $ref resolves: relative file must exist; JSON Pointer must hit a real
     node; refs inside referenced files (envelope -> common) are walked too.
     Unknown $ref forms (URL/URN/missing file/bad pointer) are ERRORS, never skipped.
  3. REAL instance validation (Draft-07 subset) — a SchemaValidator walks the
     actual keyword graph (type/const/enum/minLength/minItems/pattern/required/
     properties/items/allOf/$ref/if-then) against concrete message instances:
       - role binding: TASK=PM, ACK/PROGRESS/RESULT=EXECUTOR, REVIEW=REVIEWER
         (positive instance passes, wrong-role instance FAILS).
       - R2/R3 authorization_ref: null and "" MUST FAIL; valid id MUST PASS.
       - result rework: SAME_TASK_REVISION/NEW_TASK_REFERENCE with missing or
         malformed revision_of MUST FAIL; valid TaskId MUST PASS.
       - review REVISION_REQUIRED without revision_of/comments MUST FAIL.
  4. Design-intent anchors (informational; real enforcement is #3).

HONEST SCOPE
  - This is a DESIGN-TIME evaluator over a Draft-07 SUBSET, not a certified
    validator (ajv). Cross-message runtime rules (Executor != Reviewer),
    state-machine transitions and referential integrity (revision_of points to
    an existing task) remain VG-02. It does prove the encoded keywords reject
    the negative instances below — if a constraint is removed, a NEGA case
    will unexpectedly PASS and this script will FAIL.
"""
import glob
import json
import os
import re

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCHEMA_DIR = os.path.join(BASE, "schemas")

errors = []
pos_count = 0
neg_count = 0
schema_files = sorted(glob.glob(os.path.join(SCHEMA_DIR, "*.json")))

# --------------------------------------------------------------------------
# 1. syntax
# --------------------------------------------------------------------------
loaded = {}
for path in schema_files:
    name = os.path.basename(path)
    try:
        with open(path, encoding="utf-8") as f:
            loaded[name] = json.load(f)
        print("SYNTAX OK  ", name)
    except Exception as exc:
        errors.append(f"SYNTAX FAIL {name}: {exc}")
        print("SYNTAX FAIL", name, exc)


# --------------------------------------------------------------------------
# helpers: $ref collection + resolution
# --------------------------------------------------------------------------
def walk_refs(node, found):
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "$ref":
                found.append(value if isinstance(value, str) else "__NON_STRING_REF__")
            else:
                walk_refs(value, found)
    elif isinstance(node, list):
        for item in node:
            walk_refs(item, found)


def decode_pointer_token(token):
    return token.replace("~1", "/").replace("~0", "~")


def resolve_pointer(doc, pointer):
    if pointer in ("", "#"):
        return True, doc
    if pointer.startswith("#"):
        pointer = pointer[1:]
    if not pointer.startswith("/"):
        return False, f"unsupported pointer form: {pointer!r}"
    node = doc
    for raw in pointer[1:].split("/"):
        token = decode_pointer_token(raw)
        if isinstance(node, dict):
            if token not in node:
                return False, f"missing key {token!r} in {pointer}"
            node = node[token]
        elif isinstance(node, list):
            if not token.isdigit():
                return False, f"non-numeric index {token!r} in {pointer}"
            idx = int(token)
            if idx >= len(node):
                return False, f"index {idx} out of range in {pointer}"
            node = node[idx]
        else:
            return False, f"cannot descend into scalar at {pointer}"
    return True, node


# --------------------------------------------------------------------------
# 2. $ref resolution (files + JSON Pointer, no silent skip)
# --------------------------------------------------------------------------
ref_checks = 0
for name, doc in loaded.items():
    refs = []
    walk_refs(doc, refs)
    for ref in refs:
        ref_checks += 1
        if ref == "__NON_STRING_REF__":
            errors.append(f"REF FAIL {name}: $ref is not a string")
            print("REF FAIL  ", name, "non-string $ref")
            continue
        if "://" in ref or ref.startswith("urn:"):
            errors.append(f"REF UNKNOWN {name}: unsupported scheme in {ref!r}")
            print("REF UNKNOWN", name, ref)
            continue
        if "#" in ref:
            target_file, pointer = ref.split("#", 1)
        else:
            target_file, pointer = ref, ""
        if target_file == "":
            target_doc, where = doc, name
        else:
            if target_file not in loaded:
                errors.append(f"REF FAIL {name}: target file not found: {target_file}")
                print("REF FAIL  ", name, "target file not found:", target_file)
                continue
            target_doc, where = loaded[target_file], target_file
        ok, node_or_reason = resolve_pointer(target_doc, pointer)
        if not ok:
            errors.append(f"REF FAIL {name}: {ref} -> {node_or_reason}")
            print("REF FAIL  ", name, ref, "->", node_or_reason)
        else:
            print("REF OK    ", name, f"-> {where}{pointer or ' (whole file)'}")
print(f"REF CHECKS: {ref_checks} $ref occurrences resolved (no skips).")


# --------------------------------------------------------------------------
# 3. REAL Draft-07 subset validator
# --------------------------------------------------------------------------
TYPE_CHECKS = {
    "object": lambda v: isinstance(v, dict),
    "array": lambda v: isinstance(v, list),
    "string": lambda v: isinstance(v, str),
    "integer": lambda v: isinstance(v, int) and not isinstance(v, bool),
    "number": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool),
    "boolean": lambda v: isinstance(v, bool),
    "null": lambda v: v is None,
}


class Validator:
    def __init__(self, root_name, all_docs):
        self.root_name = root_name
        self.root = all_docs[root_name]
        self.docs = all_docs

    def resolve(self, ref, current_file):
        """Resolve a $ref to (schema_node, file). Strict — no silent skip."""
        if "://" in ref or ref.startswith("urn:"):
            raise ValueError(f"unsupported $ref scheme: {ref}")
        if "#" in ref:
            target_file, pointer = ref.split("#", 1)
        else:
            target_file, pointer = ref, ""
        if target_file == "":
            doc, fname = self.docs[current_file], current_file
        else:
            if target_file not in self.docs:
                raise ValueError(f"$ref target file not found: {target_file}")
            doc, fname = self.docs[target_file], target_file
        ok, node = resolve_pointer(doc, pointer)
        if not ok:
            raise ValueError(f"$ref pointer unresolved: {ref} -> {node}")
        return node, fname

    def validate(self, value, schema, current_file, path="$"):
        """Return a list of error strings. Empty list == valid."""
        errs = []
        if schema is True:
            return errs
        if schema is False:
            return [f"{path}: schema is false"]
        if not isinstance(schema, dict):
            return errs

        # $ref first (Draft-07 siblings besides $ref are ignored in strict mode;
        # our schemas don't rely on siblings except $ref-only nodes)
        if "$ref" in schema:
            try:
                target, tfile = self.resolve(schema["$ref"], current_file)
            except ValueError as exc:
                return [f"{path}: {exc}"]
            return self.validate(value, target, tfile, path)

        # type
        t = schema.get("type")
        if t is not None:
            types = t if isinstance(t, list) else [t]
            if not any(TYPE_CHECKS.get(x, lambda v: True)(value) for x in types):
                errs.append(f"{path}: type {types} violated (got {type(value).__name__})")
                return errs  # further checks are meaningless on wrong type

        # const / enum
        if "const" in schema and value != schema["const"]:
            errs.append(f"{path}: const {schema['const']!r} violated (got {value!r})")
        if "enum" in schema and value not in schema["enum"]:
            errs.append(f"{path}: enum {schema['enum']!r} violated (got {value!r})")

        # string constraints
        if isinstance(value, str):
            if "minLength" in schema and len(value) < schema["minLength"]:
                errs.append(f"{path}: minLength {schema['minLength']} violated (len={len(value)})")
            if "pattern" in schema and not re.search(schema["pattern"], value):
                errs.append(f"{path}: pattern {schema['pattern']!r} violated (got {value!r})")

        # numeric
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            if "minimum" in schema and value < schema["minimum"]:
                errs.append(f"{path}: minimum {schema['minimum']} violated (got {value})")

        # object constraints
        if isinstance(value, dict):
            for req in schema.get("required", []):
                if req not in value:
                    errs.append(f"{path}: required property {req!r} missing")
            props = schema.get("properties", {})
            for key, subschema in props.items():
                if key in value:
                    errs.extend(self.validate(value[key], subschema, current_file, f"{path}.{key}"))

        # array constraints
        if isinstance(value, list):
            if "minItems" in schema and len(value) < schema["minItems"]:
                errs.append(f"{path}: minItems {schema['minItems']} violated (len={len(value)})")
            if "items" in schema:
                for i, item in enumerate(value):
                    errs.extend(self.validate(item, schema["items"], current_file, f"{path}[{i}]"))

        # allOf
        for sub in schema.get("allOf", []):
            errs.extend(self.validate(value, sub, current_file, path))

        # if / then / else  (the core of conditional enforcement)
        if "if" in schema:
            cond_errs = self.validate(value, schema["if"], current_file, path + ".if")
            cond_ok = not cond_errs
            branch = schema.get("then") if cond_ok else schema.get("else")
            branch_name = "then" if cond_ok else "else"
            if branch is not None:
                errs.extend(self.validate(value, branch, current_file, path + "." + branch_name))

        return errs


def envelope(mtype, role, payload, **overrides):
    """Build a minimal valid envelope; overrides let negative cases break one field."""
    env = {
        "message_id": "MSG-TEST-0001",
        "protocol_ver": "1.0",
        "message_type": mtype,
        "task_id": "T-2026-0001",
        "revision": 1,
        "role": role,
        "sender": {"agent_id": "agent-01", "platform": "workbuddy", "integration_level": "L1"},
        "recorded_by": "AGENT",
        "source_of_truth": "github://ljt083/AgentMesh#T-2026-0001",
        "payload": payload,
        "timestamp": "2026-12-11T00:00:00Z",
    }
    env.update(overrides)
    return env


def task_payload(risk="R1", authorization_ref="AUTH-2026-0001"):
    p = {
        "title": "t", "description": "d", "owner_agent_id": "agent-01",
        "assignee_role": "EXECUTOR", "priority": "P1", "state": "READY",
        "acceptance_criteria": [{"id": "AC-1", "text": "x", "verification": "v"}],
        "evidence_requirement": ["TEST_REPORT"], "risk_level": risk,
    }
    if authorization_ref is not ...:
        p["authorization_ref"] = authorization_ref
    return p


def result_payload(rework_mode="INITIAL", revision_of=...):
    p = {
        "deliverable_refs": ["d1"], "evidence_refs": ["ev-1"],
        "self_check": {"criteria_checked": ["AC-1"], "claim": "SUBMITTED_FOR_REVIEW"},
        "rework_mode": rework_mode,
    }
    if revision_of is not ...:
        p["revision_of"] = revision_of
    return p


def review_payload(decision="ACCEPT", revision_of=..., comments="ok"):
    p = {
        "decision": decision,
        "criteria_results": [{"ac_id": "AC-1", "result": "PASS"}],
        "evidence_check": [{"evidence_id": "ev-1", "verified": True}],
        "reviewer_id": "agent-02", "comments": comments,
    }
    if revision_of is not ...:
        p["revision_of"] = revision_of
    return p


# (label, schema_file, instance, expect_valid)
CASES = [
    # --- role binding (review item 2) ---
    ("ROLE task PM ok",            "task.schema.json",  envelope("TASK", "PM", task_payload()), True),
    ("ROLE task EXECUTOR bad",     "task.schema.json",  envelope("TASK", "EXECUTOR", task_payload()), False),
    ("ROLE result EXECUTOR ok",    "result.schema.json", envelope("RESULT", "EXECUTOR", result_payload()), True),
    ("ROLE result REVIEWER bad",   "result.schema.json", envelope("RESULT", "REVIEWER", result_payload()), False),
    ("ROLE review REVIEWER ok",    "review.schema.json", envelope("REVIEW", "REVIEWER", review_payload()), True),
    ("ROLE review EXECUTOR bad",   "review.schema.json", envelope("REVIEW", "EXECUTOR", review_payload()), False),
    ("ROLE ack EXECUTOR ok",       "acknowledgement.schema.json", envelope("ACKNOWLEDGEMENT", "EXECUTOR", {"accepted": True, "capabilities_confirmed": True}), True),
    ("ROLE ack PM bad",            "acknowledgement.schema.json", envelope("ACKNOWLEDGEMENT", "PM", {"accepted": True, "capabilities_confirmed": True}), False),

    # --- R2/R3 authorization_ref non-empty (review item 2 of round 2) ---
    ("AUTH R2 valid id ok",        "task.schema.json", envelope("TASK", "PM", task_payload("R2", "AUTH-2026-0001")), True),
    ("AUTH R2 null bad",           "task.schema.json", envelope("TASK", "PM", task_payload("R2", None)), False),
    ("AUTH R2 empty bad",          "task.schema.json", envelope("TASK", "PM", task_payload("R2", "")), False),
    ("AUTH R2 missing bad",        "task.schema.json", envelope("TASK", "PM", task_payload("R2", ...)), False),
    ("AUTH R3 null bad",           "task.schema.json", envelope("TASK", "PM", task_payload("R3", None)), False),
    ("AUTH R3 empty bad",          "task.schema.json", envelope("TASK", "PM", task_payload("R3", "")), False),
    ("AUTH R1 no ref ok",          "task.schema.json", envelope("TASK", "PM", task_payload("R1", ...)), True),

    # --- result revision_of conditional + TaskId pattern (round 2 items 3/4) ---
    ("REWORK initial no rev ok",   "result.schema.json", envelope("RESULT", "EXECUTOR", result_payload("INITIAL")), True),
    ("REWORK same-task missing bad","result.schema.json", envelope("RESULT", "EXECUTOR", result_payload("SAME_TASK_REVISION")), False),
    ("REWORK new-task missing bad", "result.schema.json", envelope("RESULT", "EXECUTOR", result_payload("NEW_TASK_REFERENCE")), False),
    ("REWORK malformed TaskId bad","result.schema.json", envelope("RESULT", "EXECUTOR", result_payload("SAME_TASK_REVISION", "not-a-taskid")), False),
    ("REWORK valid TaskId ok",     "result.schema.json", envelope("RESULT", "EXECUTOR", result_payload("SAME_TASK_REVISION", "T-2026-0002")), True),

    # --- review REVISION_REQUIRED conditional (review item 4) ---
    ("REVIEW revision missing bad","review.schema.json", envelope("REVIEW", "REVIEWER", review_payload("REVISION_REQUIRED", ..., "fix it")), False),
    ("REVIEW revision no comments bad","review.schema.json", envelope("REVIEW", "REVIEWER", review_payload("REVISION_REQUIRED", "T-2026-0002", "")), False),
    ("REVIEW revision complete ok","review.schema.json", envelope("REVIEW", "REVIEWER", review_payload("REVISION_REQUIRED", "T-2026-0002", "fix it")), True),
    ("REVIEW accept ok",           "review.schema.json", envelope("REVIEW", "REVIEWER", review_payload("ACCEPT")), True),
]

print("\n=== REAL DRAFT-07 INSTANCE VALIDATION ===")
for label, sfile, instance, expect_valid in CASES:
    if sfile not in loaded:
        errors.append(f"INSTANCE {label}: schema file missing {sfile}")
        print("INSTANCE FAIL", label, "missing schema", sfile)
        continue
    v = Validator(sfile, loaded)
    errs = v.validate(instance, v.root, sfile)
    actually_valid = not errs
    if actually_valid == expect_valid:
        if expect_valid:
            pos_count += 1
            print("POS OK    ", label, "(accepted as expected)")
        else:
            neg_count += 1
            print("NEG OK    ", label, "(rejected as expected)")
    else:
        errors.append(f"INSTANCE {label}: expected {'valid' if expect_valid else 'invalid'} but got "
                      f"{'valid' if actually_valid else 'invalid'}; errs={errs[:3]}")
        print("INSTANCE FAIL", label, "expected", "valid" if expect_valid else "invalid",
              "got", "valid" if actually_valid else "invalid", errs[:3])
print(f"INSTANCE CHECKS: {pos_count} positive + {neg_count} negative cases behaved as expected.")


# --------------------------------------------------------------------------
# 4. design-intent anchors (informational; real enforcement is section 3)
# --------------------------------------------------------------------------
def dump(node):
    return json.dumps(node, ensure_ascii=False)

anchors = [
    ("result.schema.json", "SUBMITTED_FOR_REVIEW", "Executor 不得声明 ACCEPTED"),
    ("task.schema.json", "authorization_ref", "R2/R3 授权引用锚点"),
    ("task.schema.json", "acceptance_criteria", "任务必须含验收标准"),
    ("review.schema.json", "evidence_check", "验收须核验证据"),
    ("evidence.schema.json", "scope", "证据须映射验收标准"),
    ("common.schema.json", "CONFIDENTIAL", "机密级别枚举（DEC-P0-04）"),
]
for fname, token, desc in anchors:
    doc = loaded.get(fname)
    if doc is None:
        errors.append(f"ANCHOR FILE MISSING {fname}")
        continue
    if token in dump(doc):
        print("ANCHOR OK  ", fname, token, "-", desc)
    else:
        errors.append(f"ANCHOR MISSING {fname}: {token} ({desc})")
        print("ANCHOR MISS", fname, token, "-", desc)

print()
if errors:
    print(f"RESULT: FAIL ({len(errors)} issues)")
    for e in errors:
        print(" -", e)
    raise SystemExit(1)
print("RESULT: PASS - syntax / refs / real Draft-07 instance validation OK")
print(f"EVIDENCE: {ref_checks} refs resolved; {pos_count} positive + {neg_count} negative instances validated.")
print("NOTE: Design-time Draft-07 SUBSET evaluator, NOT ajv-certified. Cross-message rules,")
print("      state-machine transitions and referential integrity remain runtime / VG-02.")
