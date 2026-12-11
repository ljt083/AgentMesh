"""Phase 0 Schema structural check (design-time only, not a runtime validator).

Checks:
1. JSON syntax of all schemas.
2. All $ref -> common.schema.json definitions resolve.
3. Business-rule anchors required by PM decisions exist as declared design intent.
"""
import glob
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCHEMA_DIR = os.path.join(BASE, "schemas")

errors = []
schema_files = sorted(glob.glob(os.path.join(SCHEMA_DIR, "*.json")))

# 1. syntax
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

common = loaded.get("common.schema.json", {})
defs = set(common.get("definitions", {}).keys())

# 2. $ref resolution to common definitions
for name, doc in loaded.items():
    refs = []

    def walk(node):
        if isinstance(node, dict):
            for key, value in node.items():
                if key == "$ref" and isinstance(value, str):
                    refs.append(value)
                else:
                    walk(value)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    walk(doc)
    for ref in refs:
        if ref.startswith("common.schema.json#/definitions/"):
            target = ref.split("/")[-1]
            if target not in defs:
                errors.append(f"REF FAIL {name}: unresolved {ref}")
                print("REF FAIL  ", name, ref)
        elif ref.startswith("envelope.schema.json"):
            continue
        else:
            errors.append(f"REF UNKNOWN {name}: {ref}")
            print("REF UNKNOWN", name, ref)
    if refs:
        print("REF OK     ", name, f"({len(refs)} refs)")

# 3. design-intent anchors (NOT runtime business-rule validation)
def dump(node):
    return json.dumps(node, ensure_ascii=False)

anchors = [
    ("result.schema.json", "SUBMITTED_FOR_REVIEW", "Executor 不得声明 ACCEPTED"),
    ("task.schema.json", "authorization_ref", "R2/R3 授权引用锚点"),
    ("task.schema.json", "acceptance_criteria", "任务必须含验收标准"),
    ("review.schema.json", "revision_of", "返工关联原任务"),
    ("review.schema.json", "evidence_check", "验收须核验证据"),
    ("evidence.schema.json", "scope", "证据须映射验收标准"),
    # CONFIDENTIAL resolves via $ref to common.Sensitivity; check both the enum and DEC anchor.
    ("common.schema.json", "CONFIDENTIAL", "机密级别枚举（DEC-P0-04）"),
    ("evidence.schema.json", "DEC-P0-04", "机密双权限设计意图（DEC-P0-04）"),
]
for fname, token, desc in anchors:
    doc = loaded.get(fname)
    if doc is None:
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
print("RESULT: PASS - syntax/ref/anchor checks OK")
print("NOTE: This is a design-time structural check. It does NOT claim runtime business-rule validation.")
