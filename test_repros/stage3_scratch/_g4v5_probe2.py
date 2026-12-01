#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""G4v5 probe #2: (a) universe_v6_rebased excluded accounting; (b) canonical
digest of judgment_manifest_v8.json vs the banked rehearsal manifest_sha256;
(c) compact per-rule digest of the v8 proof records (status/primary reason/
witnesses/exemption) for the later decomposition; (d) R4b witness inventory.

Read-only. Writes _g4v5_probe_rules_v8.json next to this script.
"""
import collections
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(HERE)))
SCRATCH = os.path.join(ROOT, "test_repros", "stage3_scratch")


def canonical(data):
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest(data):
    return hashlib.sha256(canonical(data).encode("utf-8")).hexdigest()


def load(path):
    with open(path, "r", encoding="utf-8-sig") as fh:
        return json.load(fh)


out = {}

# ---- (a) universe excluded accounting ------------------------------------ #
uni = load(os.path.join(ROOT, ".trae", "specs", "achieve-any-syntax-completeness",
                        "rounds", "round13", "rows", "universe_v6_rebased.json"))
excl = uni.get("excluded_rules") or []
out["universe_v6_rebased"] = {
    "total_rules": uni.get("total_rules"),
    "rules_len": len(uni.get("rules") or []),
    "excluded_count_field": uni.get("excluded_count"),
    "excluded_rules_len": len(excl),
    "excluded_ids": [r.get("rule_id") for r in excl][:100],
    "rescued_count": uni.get("rescued_count"),
    "rebase_meta_keys": list((uni.get("rebase_meta") or {}).keys())[:20],
}

# ---- (b) manifest digest vs banked rehearsal ------------------------------ #
man = load(os.path.join(SCRATCH, "judgment_manifest_v8.json"))
rec = load(os.path.join(SCRATCH, "proof_records_stage3_b1_v8.json"))
man_canon = digest(man)
reh = rec.get("g4_check_rehearsal") or {}
out["manifest_digest_check"] = {
    "digest(judgment_manifest_v8.json)": man_canon,
    "rehearsal_manifest_sha256": reh.get("manifest_sha256"),
    "match": man_canon == reh.get("manifest_sha256"),
}

# ---- (c) compact per-rule digest of v8 proof records ----------------------- #
PRIMARY_ORDER = ["predicate_not_located", "no_occurrence_in_J",
                 "predicate_false_at_site", "negative_witness_missing",
                 "guard_only_symbol_not_observed", "other"]
rules_out = []
for r in rec.get("rules") or []:
    codes = [x.get("code") for x in (r.get("reasons") or [])]
    primary = "other"
    if r.get("status") == "proved":
        primary = None
    else:
        for c in PRIMARY_ORDER:
            if c in codes:
                primary = c
                break
    rules_out.append({
        "rule_id": r["rule_id"],
        "symbol": r.get("symbol"),
        "status": r.get("status"),
        "primary_reason": primary,
        "reasons": codes,
        "notes": r.get("notes") or [],
        "positive_witness": (r.get("witnesses") or {}).get("positive") or [],
        "negative_witness": (r.get("witnesses") or {}).get("negative") or [],
        "exempted": r.get("structural_negative_exemption") is not None,
        "b1_downgrade": r.get("b1_downgrade") is not None,
        "measurement": {
            "evaluations": (r.get("measurement") or {}).get("predicate_evaluations"),
            "true_evaluations": (r.get("measurement") or {}).get("true_evaluations"),
            "false_evaluations": (r.get("measurement") or {}).get("false_evaluations"),
            "pyc_runs_reaching_site": (r.get("measurement") or {}).get("pyc_runs_reaching_site"),
            "pyc_runs_with_true": (r.get("measurement") or {}).get("pyc_runs_with_true"),
            "pyc_runs_false_only": (r.get("measurement") or {}).get("pyc_runs_false_only"),
        },
        "semantic_domain": r.get("semantic_domain") or {},
    })
out["rules_v8_compact"] = {
    "n": len(rules_out),
    "statuses": dict(collections.Counter(r["status"] for r in rules_out)),
    "primary_reasons": dict(collections.Counter(
        r["primary_reason"] or "proved" for r in rules_out)),
}

# ---- (d) R4b witness inventory --------------------------------------------- #
r4b = [r for r in rules_out if (r.get("positive_witness") or [""])[0].startswith("JS-B1-R4B")]
out["r4b_witnesses"] = {
    "count": len(r4b),
    "rules": [{"rule_id": r["rule_id"], "symbol": r["symbol"],
               "status": r["status"], "positive": r["positive_witness"],
               "exempted": r["exempted"]} for r in r4b],
}

dest = os.path.join(HERE, "_g4v5_probe_rules_v8.json")
with open(dest, "w", encoding="utf-8", newline="\n") as fh:
    json.dump({"meta": out, "rules": rules_out}, fh, ensure_ascii=False, indent=1)
    fh.write("\n")

print("universe: total=%s rules=%d excluded_count=%s excluded_len=%d rescued=%s"
      % (uni.get("total_rules"), len(uni.get("rules") or []),
         uni.get("excluded_count"), len(excl), uni.get("rescued_count")))
print("excluded_ids_first10:", out["universe_v6_rebased"]["excluded_ids"][:10])
print("manifest digest match:", out["manifest_digest_check"]["match"])
print("  digest:", out["manifest_digest_check"]["digest(judgment_manifest_v8.json)"])
print("  rehearsal:", out["manifest_digest_check"]["rehearsal_manifest_sha256"])
print("rules compact:", json.dumps(out["rules_v8_compact"], ensure_ascii=False))
print("R4b witnesses:", len(r4b), [r["rule_id"] for r in r4b])
print("exempted rules:", [r["rule_id"] for r in rules_out if r["exempted"]])
print("wrote", dest)
