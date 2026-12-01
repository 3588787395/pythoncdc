#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""G4v5 probe #3: traces_v4 structure, stale-id accounting vs the v8 jspace,
and the effective coverage decomposition of the banked empty_cov=82.

Read-only. Writes _g4v5_probe_v4_out.json next to this script.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(HERE)))
G4 = os.path.join(ROOT, ".trae", "specs", "achieve-any-syntax-completeness",
                  "rounds", "round13", "jspace_v3", "fresh", "gate_g4")
SCRATCH = os.path.join(ROOT, "test_repros", "stage3_scratch")


def load(path):
    with open(path, "r", encoding="utf-8-sig") as fh:
        return json.load(fh)


out = {}

v4 = load(os.path.join(G4, "traces_v4.json"))
v8_js = load(os.path.join(SCRATCH, "judgment_space_stage3_b1_v8.json"))
uni = load(os.path.join(ROOT, ".trae", "specs", "achieve-any-syntax-completeness",
                        "rounds", "round13", "rows", "universe_v6_rebased.json"))
rec8 = load(os.path.join(SCRATCH, "proof_records_stage3_b1_v8.json"))
reh = rec8.get("g4_check_rehearsal") or {}

recs = v4.get("records") or []
keys0 = sorted(recs[0].keys()) if recs else []
out["traces_v4"] = {
    "record_count": len(recs),
    "record_keys": keys0,
    "distinct_entry_ids": len({r.get("entry_id") for r in recs}),
    "distinct_pycs_in_records": len({str(r.get("pyc") or "").replace("\\", "/") for r in recs}),
}

v8_ids = {e.get("id") for e in v8_js.get("entries") or []}
v4_ids = {r.get("entry_id") for r in recs}
out["stale_ids"] = {
    "v4_entry_ids_not_in_v8_jspace": sorted(v4_ids - v8_ids),
    "count": len(v4_ids - v8_ids),
    "v8_ids_not_in_v4": len(v8_ids - v4_ids),
}

# effective coverage of the banked rehearsal (traces_v4 against universe 264)
uni_ids = {r["rule_id"] for r in uni.get("rules") or []}
v4_hit = set()
per_rule_cov = {}
for r in recs:
    for rid in (r.get("rule_ids") or []):
        v4_hit.add(rid)
        per_rule_cov.setdefault(rid, set()).add(r.get("entry_id"))
empty_cov_rules = sorted(rid for rid in uni_ids if rid not in v4_hit)
out["coverage_v4_effective"] = {
    "universe_rules": len(uni_ids),
    "covered_by_v4": len(uni_ids & v4_hit),
    "empty_cov": len(empty_cov_rules),
    "empty_cov_rules": empty_cov_rules,
    "matches_banked_rehearsal_empty_cov_rules":
        empty_cov_rules == sorted(reh.get("empty_cov_rules") or []),
    "v4_hit_outside_universe": len(v4_hit - uni_ids),
}

# decomposition of the banked empty_cov=82 by v8 record status/primary reason
rules8 = {r["rule_id"]: r for r in rec8.get("rules") or []}
PRIMARY_ORDER = ["predicate_not_located", "no_occurrence_in_J",
                 "predicate_false_at_site", "negative_witness_missing",
                 "guard_only_symbol_not_observed", "other"]
groups = {}
for rid in empty_cov_rules:
    r8 = rules8.get(rid)
    if r8 is None:
        g = "not_in_v8_records"
    elif r8.get("status") == "proved":
        g = "proved_but_uncovered"
    else:
        codes = [x.get("code") for x in (r8.get("reasons") or [])]
        g = "other"
        for c in PRIMARY_ORDER:
            if c in codes:
                g = c
                break
    groups.setdefault(g, []).append(rid)
out["banked_empty_cov_decomposition"] = {
    k: {"count": len(v), "rules": sorted(v)} for k, v in sorted(groups.items())
}

dest = os.path.join(HERE, "_g4v5_probe_v4_out.json")
with open(dest, "w", encoding="utf-8", newline="\n") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
    fh.write("\n")

print("traces_v4:", json.dumps(out["traces_v4"], ensure_ascii=False))
print("stale ids vs v8 jspace:", out["stale_ids"]["count"],
      "| v8-not-in-v4:", out["stale_ids"]["v8_ids_not_in_v4"])
print("stale list:", out["stale_ids"]["v4_entry_ids_not_in_v8_jspace"])
print("coverage_v4_effective:", json.dumps(
    {k: v for k, v in out["coverage_v4_effective"].items()
     if k != "empty_cov_rules"}, ensure_ascii=False))
print("banked empty_cov decomposition:",
      json.dumps({k: v["count"] for k, v in out["banked_empty_cov_decomposition"].items()},
                 ensure_ascii=False))
print("wrote", dest)
