"""Phase 0 Schema structural check (design-time only, NOT a runtime validator).

WHAT THIS CHECKS
  1. JSON syntax of every *.json schema in schemas/.
  2. Every $ref is resolved: relative file target must exist and be a schema we
     loaded; the JSON Pointer after '#' must resolve to a real node in that
     target. Refs inside referenced files (e.g. envelope -> common) are covered
     because every schema file is walked, not skipped.
  3. Unknown / unsupported $ref forms (URLs, URN, missing file, bad pointer)
     are ERRORS. Nothing is silently passed.
  4. Design-intent anchors required by the review: envelope.role const per
     protocol type, and Draft-07 if/then conditional revision_of requirements.

WHAT THIS DOES NOT CHECK (kept explicit, per ChatGPT review)
  - This is NOT runtime business-rule validation. Cross-message rules
    (e.g. "Executor of RESULT must not be the REVIEWER"), state-machine legal
    transitions, and referential integrity (revision_of points to a task that
    actually exists) are NOT verified here. Those are runtime protocol rules
    and belong to validation gate VG-02 (ajv + integration tests).
"""
import glob
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCHEMA_DIR = os.path.join(BASE, "schemas")

errors = []
ref_checks = 0
schema_files = sorted(glob.glob(os.path.join(SCHEMA_DIR, "*.json")))

# ---------- 1. syntax ----------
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


# ---------- helpers ----------
def walk_refs(node, found):
    """Collect every $ref string anywhere in a JSON document."""
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "$ref":
                if isinstance(value, str):
                    found.append(value)
                else:
                    found.append("__NON_STRING_REF__")
            else:
                walk_refs(value, found)
    elif isinstance(node, list):
        for item in node:
            walk_refs(item, found)


def decode_pointer_token(token):
    return token.replace("~1", "/").replace("~0", "~")


def resolve_pointer(doc, pointer):
    """Resolve a JSON Pointer. Accepts '/a/b/0', '#/a/b/0', '' or '#'.
    Returns (ok, node_or_reason)."""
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


# ---------- 2. $ref resolution (files + JSON Pointer, no silent skip) ----------
for name, doc in loaded.items():
    refs = []
    walk_refs(doc, refs)
    for ref in refs:
        ref_checks += 1
        if ref == "__NON_STRING_REF__":
            errors.append(f"REF FAIL {name}: $ref is not a string")
            print("REF FAIL  ", name, "non-string $ref")
            continue
        # Supported form: relative schema file, optionally + #/JSON/Pointer.
        # Anything with a scheme (http:, https:, urn:) is unsupported here.
        if "://" in ref or ref.startswith("urn:"):
            errors.append(f"REF UNKNOWN {name}: unsupported scheme in {ref!r}")
            print("REF UNKNOWN", name, ref)
            continue
        if "#" in ref:
            target_file, pointer = ref.split("#", 1)
        else:
            target_file, pointer = ref, ""
        if target_file == "":
            target_doc = doc  # local ref within same file
            where = name
        else:
            if target_file not in loaded:
                errors.append(f"REF FAIL {name}: target file not found: {target_file}")
                print("REF FAIL  ", name, "target file not found:", target_file)
                continue
            target_doc = loaded[target_file]
            where = target_file
        ok, node_or_reason = resolve_pointer(target_doc, pointer)
        if not ok:
            errors.append(f"REF FAIL {name}: {ref} -> {node_or_reason}")
            print("REF FAIL  ", name, ref, "->", node_or_reason)
        else:
            print("REF OK    ", name, f"-> {where}{pointer or ' (whole file)'}")
print(f"REF CHECKS: {ref_checks} $ref occurrences resolved (no skips).")


# ---------- 3. design-intent anchors ----------
def dump(node):
    return json.dumps(node, ensure_ascii=False)


anchors = [
    ("result.schema.json", "SUBMITTED_FOR_REVIEW", "Executor 不得声明 ACCEPTED"),
    ("task.schema.json", "authorization_ref", "R2/R3 授权引用锚点"),
    ("task.schema.json", "acceptance_criteria", "任务必须含验收标准"),
    ("review.schema.json", "evidence_check", "验收须核验证据"),
    ("evidence.schema.json", "scope", "证据须映射验收标准"),
    ("common.schema.json", "CONFIDENTIAL", "机密级别枚举（DEC-P0-04）"),
    ("evidence.schema.json", "DEC-P0-04", "机密双权限设计意图（DEC-P0-04）"),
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

# 3b. role const per protocol (ChatGPT review item 2)
role_const = {
    "task.schema.json": "PM",
    "acknowledgement.schema.json": "EXECUTOR",
    "progress.schema.json": "EXECUTOR",
    "result.schema.json": "EXECUTOR",
    "review.schema.json": "REVIEWER",
}
for fname, expected in role_const.items():
    doc = loaded.get(fname, {})
    text = dump(doc)
    needle = f'"const": "{expected}"'
    if needle in text and '"role"' in text:
        print("ROLE OK    ", fname, "role.const =", expected)
    else:
        errors.append(f"ROLE FAIL {fname}: missing role const {expected}")
        print("ROLE FAIL  ", fname, "expected", expected)

# 3c. conditional revision_of requirements (ChatGPT review item 4)
cond_checks = [
    ("result.schema.json", "SAME_TASK_REVISION", "NEW_TASK_REFERENCE",
     "RESULT 返工两模式条件必填 revision_of"),
    ("review.schema.json", "REVISION_REQUIRED", None,
     "REVIEW 返工条件必填 revision_of"),
]
for fname, cond_a, cond_b, desc in cond_checks:
    doc = loaded.get(fname, {})
    text = dump(doc)
    has_if = '"if"' in text and '"then"' in text
    has_rev = '"revision_of"' in text
    has_cond = cond_a in text and (cond_b is None or cond_b in text)
    if has_if and has_rev and has_cond:
        print("COND OK    ", fname, "-", desc)
    else:
        errors.append(f"COND FAIL {fname}: {desc} (if/then or condition tokens missing)")
        print("COND FAIL  ", fname, "-", desc)

print()
if errors:
    print(f"RESULT: FAIL ({len(errors)} issues)")
    for e in errors:
        print(" -", e)
    raise SystemExit(1)
print("RESULT: PASS - syntax / ref / anchor / role / condition checks OK")
print("NOTE: Design-time structural check ONLY. It does NOT claim runtime business-rule validation (see VG-02).")
