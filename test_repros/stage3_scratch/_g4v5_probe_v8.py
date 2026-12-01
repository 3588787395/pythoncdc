#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""G4v5 probe #1: read the banked v8 chain headers (options / rehearsal / counts)
and reconcile universe_v6_rebased vs judgment_manifest_v8.

Read-only. Writes _g4v5_probe_v8_out.json next to this script.
"""
import collections
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(HERE)))

SCRATCH = os.path.join(ROOT, "test_repros", "stage3_scratch")
UNIVERSE = os.path.join(ROOT, ".trae", "specs", "achieve-any-syntax-completeness",
                        "rounds", "round13", "rows", "universe_v6_rebased.json")


def sha16_file(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()[:16]


def canonical(data):
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest(data):
    return hashlib.sha256(canonical(data).encode("utf-8")).hexdigest()


def load(path):
    with open(path, "r", encoding="utf-8-sig") as fh:
        return json.load(fh)


out = {}

# ---- 1. banked v8 proof records ----------------------------------------- #
p_rec = os.path.join(SCRATCH, "proof_records_stage3_b1_v8.json")
rec = load(p_rec)
out["proof_records_v8"] = {
    "path": p_rec, "file_sha16": sha16_file(p_rec),
    "tool": rec.get("tool"), "version": rec.get("version"),
    "checker_id": rec.get("checker_id"),
    "definition_version": (rec.get("definition") or {}).get("version"),
    "inputs": rec.get("inputs"),
    "options": rec.get("options"),
    "runs": {k: v for k, v in (rec.get("runs") or {}).items()
             if k not in ("anchor_files",)},
    "elapsed_seconds": rec.get("elapsed_seconds"),
    "counts": rec.get("counts"),
    "g4_check_rehearsal": rec.get("g4_check_rehearsal"),
    "rules_len": len(rec.get("rules") or []),
    "statuses": dict(collections.Counter(r.get("status") for r in rec.get("rules") or [])),
    "exempted": [r["rule_id"] for r in rec.get("rules") or []
                 if r.get("structural_negative_exemption") is not None],
}

# ---- 2. judgment manifest v8 --------------------------------------------- #
p_man = os.path.join(SCRATCH, "judgment_manifest_v8.json")
man = load(p_man)
out["judgment_manifest_v8"] = {
    "path": p_man, "file_sha16": sha16_file(p_man),
    "tool": man.get("tool"), "version": man.get("version"),
    "total_rules": man.get("total_rules"),
    "universe_sha256": man.get("universe_sha256"),
    "rules_len": len(man.get("rules") or []),
    "statuses": dict(collections.Counter(r.get("status") for r in man.get("rules") or [])),
    "keys": list(man.keys()),
}

# ---- 3. universe_v6_rebased ---------------------------------------------- #
uni = load(UNIVERSE)
out["universe_v6_rebased"] = {
    "path": UNIVERSE, "file_sha16": sha16_file(UNIVERSE),
    "tool": uni.get("tool"), "version": uni.get("version"),
    "total_rules": uni.get("total_rules"),
    "rules_len": len(uni.get("rules") or []),
    "canonical_digest16": digest(uni)[:16],
    "keys": list(uni.keys()),
}
u_ids = [r["rule_id"] for r in uni.get("rules") or []]
out["universe_v6_rebased"]["distinct_rule_ids"] = len(set(u_ids))

# ---- 4. v8 jspace --------------------------------------------------------- #
p_js = os.path.join(SCRATCH, "judgment_space_stage3_b1_v8.json")
js = load(p_js)
entries = js.get("entries") or []
pycs = sorted({str(e.get("pyc") or "").replace("\\", "/") for e in entries if e.get("pyc")})
eids = [e.get("id") for e in entries if e.get("id")]
out["judgment_space_v8"] = {
    "path": p_js, "file_sha16": sha16_file(p_js),
    "tool": js.get("tool"), "version": js.get("version"),
    "keys": [k for k in js.keys() if k != "entries"],
    "nonentry_summary": {k: js[k] for k in js.keys()
                         if k not in ("entries",) and not isinstance(js[k], (list, dict))},
    "entries": len(entries),
    "distinct_entry_ids": len(set(eids)),
    "distinct_pyc": len(pycs),
    "missing_pyc_files": sum(1 for p in pycs if not os.path.isfile(p)),
    "first_pycs": pycs[:3],
}

# ---- 5. cross checks ------------------------------------------------------ #
uni_canon = digest(uni)
man_uni = out["judgment_manifest_v8"]["universe_sha256"]
out["cross_checks"] = {
    "universe_rules_vs_manifest_total": [
        out["universe_v6_rebased"]["rules_len"],
        out["judgment_manifest_v8"]["total_rules"],
        out["judgment_manifest_v8"]["rules_len"],
    ],
    "universe_canonical_digest16 == manifest.universe_sha256[:16]": uni_canon[:16] == (man_uni or "")[:16],
    "manifest_universe_sha16": (man_uni or "")[:16],
    "universe_canonical_sha16": uni_canon[:16],
}

dest = os.path.join(HERE, "_g4v5_probe_v8_out.json")
with open(dest, "w", encoding="utf-8", newline="\n") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
    fh.write("\n")

# console digest (full rehearsal + options verbatim)
print("=== proof_records_stage3_b1_v8 header ===")
print("file_sha16:", out["proof_records_v8"]["file_sha16"])
print("tool/version/checker:", rec.get("tool"), rec.get("version"), rec.get("checker_id"))
print("options:", json.dumps(rec.get("options"), ensure_ascii=False, sort_keys=True))
print("inputs:", json.dumps(rec.get("inputs"), ensure_ascii=False, sort_keys=True))
print("runs:", json.dumps(out["proof_records_v8"]["runs"], ensure_ascii=False, sort_keys=True))
print("statuses:", out["proof_records_v8"]["statuses"])
print("rules_len:", out["proof_records_v8"]["rules_len"])
print("exempted(%d):" % len(out["proof_records_v8"]["exempted"]),
      out["proof_records_v8"]["exempted"])
print("=== g4_check_rehearsal (verbatim) ===")
print(json.dumps(rec.get("g4_check_rehearsal"), ensure_ascii=False, indent=1, sort_keys=True))
print("=== judgment_manifest_v8 ===")
print(json.dumps({k: v for k, v in out["judgment_manifest_v8"].items() if k != "keys"},
                 ensure_ascii=False, indent=1))
print("=== universe_v6_rebased ===")
print(json.dumps(out["universe_v6_rebased"], ensure_ascii=False, indent=1))
print("=== judgment_space_v8 ===")
print(json.dumps(out["judgment_space_v8"], ensure_ascii=False, indent=1))
print("=== cross checks ===")
print(json.dumps(out["cross_checks"], ensure_ascii=False, indent=1))
print("wrote", dest)
