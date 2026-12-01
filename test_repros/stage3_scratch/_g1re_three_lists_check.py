# -*- coding: utf-8 -*-
"""G1 recheck r225 (_g1re_three_lists_check.py): TASK5_THREE_LISTS ledger cross-check.

Read-only. Cross-checks, item by item:
  1. bank audit entries (376)  <->  space excluded entries (376): id set equality,
     per-id pyc / p_j / dedicated-probe-note consistency, and the space's own
     pyc_sha256 / p_j_sha256 fields vs the actual files on disk.
  2. TASK5_THREE_LISTS.md rr-v5r76 aggregate claims vs recomputed numbers.
  3. staged dedicated probes (tiu/tlb/sched/qh/fn/live) byte-identity vs source pycs.
  4. r225 fresh re-run (run A + probe re-run) reproduces the same ledger.
"""
import hashlib
import json
import os
import sys

ROOT = r"F:\Downloads\pythoncdc-main"
FRESH = os.path.join(ROOT, ".trae", "specs", "achieve-any-syntax-completeness",
                     "rounds", "round13", "jspace_v3", "fresh")
SCRATCH = os.path.join(ROOT, "test_repros", "stage3_scratch")
ATT = os.path.join(ROOT, ".trae", "specs", "attain-true-completeness")


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load(path):
    with open(path, "r", encoding="utf-8-sig") as fh:
        return json.load(fh)


def main():
    bank = load(os.path.join(FRESH, "REAL_PACKAGE_AUDIT.json"))
    space = load(os.path.join(FRESH, "judgment_space_v3m_b275.json"))
    run_a = load(os.path.join(FRESH, "REAL_PACKAGE_AUDIT_R224RECHECK.json"))
    probes_new = load(os.path.join(SCRATCH, "_g1re_audit_rerun_probes.json"))
    out = {}

    # ---------- 1. per-item ledger 1:1 ----------
    audit_entries = bank["entries"]              # 376 rows (module_level flag inside)
    ml_table = bank["module_level"]              # 10-row focused view (subset)
    space_by_id = {}
    for e in space["entries"]:
        if e.get("status") == "excluded":
            space_by_id[e["id"]] = e
    audit_ids = [r["id"] for r in audit_entries]
    out["audit_entries_count"] = len(audit_entries)
    out["audit_ids_unique"] = len(set(audit_ids)) == len(audit_ids)
    out["space_excluded_count"] = len(space_by_id)
    out["id_sets_equal"] = set(audit_ids) == set(space_by_id)
    out["ml_table_count"] = len(ml_table)
    out["ml_table_subset_of_entries"] = set(r["id"] for r in ml_table) <= set(audit_ids)

    # actual file hashes (7 pycs, 7 p_j) computed once
    pyc_sha_actual = {}
    for row in bank["pycs"]:
        pyc_sha_actual[row["pyc"]] = sha256_file(os.path.join(ROOT, row["pyc"]))
    pj_sha_actual = {}
    for row in bank["pycs"]:
        for p_j in row["p_j"]:
            pj_sha_actual[p_j] = sha256_file(os.path.join(ROOT, p_j))

    per_id_ok = True
    mismatches = []
    for row in audit_entries:
        sp = space_by_id.get(row["id"])
        if sp is None:
            per_id_ok = False
            mismatches.append({"id": row["id"], "issue": "missing in space excluded"})
            continue
        if sp.get("pyc") != row["pyc"]:
            per_id_ok = False
            mismatches.append({"id": row["id"], "issue": "pyc differs",
                               "space": sp.get("pyc"), "audit": row["pyc"]})
        if sp.get("pyc_sha256") != pyc_sha_actual.get(row["pyc"]):
            per_id_ok = False
            mismatches.append({"id": row["id"], "issue": "space pyc_sha256 != file"})
        if sp.get("p_j") != row["p_j"]:
            per_id_ok = False
            mismatches.append({"id": row["id"], "issue": "p_j differs",
                               "space": sp.get("p_j"), "audit": row["p_j"]})
        if sp.get("p_j_sha256") != pj_sha_actual.get(row["p_j"]):
            per_id_ok = False
            mismatches.append({"id": row["id"], "issue": "space p_j_sha256 != file"})
        notes = [ev.get("note", "") for ev in sp.get("required_evidence", [])]
        has_dedicated_note = any("本单元专属见证探针" in n for n in notes)
        has_no_probe_note = any("本单元尚无专属探针" in n for n in notes)
        if has_dedicated_note != row["dedicated_probe"]:
            per_id_ok = False
            mismatches.append({"id": row["id"], "issue": "dedicated note flag differs"})
        if row["dedicated_probe"] and has_no_probe_note:
            per_id_ok = False
            mismatches.append({"id": row["id"], "issue": "both note kinds present"})
    out["per_id_all_consistent"] = per_id_ok
    out["per_id_mismatch_count"] = len(mismatches)
    out["per_id_mismatches_first10"] = mismatches[:10]

    # ---------- 2. TASK5 rr-v5r76 aggregate claims ----------
    blocked_pycs = [p for p, r in bank["probes"].items() if r["status"] == "FAIL"]
    ok_pycs = [p for p, r in bank["probes"].items() if r["status"] == "OK"]
    non_ml = [r for r in audit_entries if not r["module_level"]]
    ml_rows = [r for r in audit_entries if r["module_level"]]
    agg = {
        "excluded": len(audit_entries),
        "distinct_pyc": len({r["pyc"] for r in audit_entries}),
        "probes_fail_bank": len(blocked_pycs),
        "probes_ok_bank": len(ok_pycs),
        "module_level": len(ml_rows),
        "non_module_level": len(non_ml),
        "non_module_on_blocked_pycs": sum(1 for r in non_ml if r["pyc"] in blocked_pycs),
        "non_module_no_dedicated": sum(1 for r in non_ml if not r["dedicated_probe"]),
        "dedicated_total": sum(1 for r in audit_entries if r["dedicated_probe"]),
        "no_dedicated_total": sum(1 for r in audit_entries if not r["dedicated_probe"]),
        "closable_now": sum(1 for r in audit_entries if r.get("closable_now")),
        "no_dedicated_ids": sorted(r["id"] for r in audit_entries if not r["dedicated_probe"]),
        "module_level_ids": sorted(r["id"] for r in ml_rows),
    }
    variant_of = {r["id"]: r["variant"] for r in audit_entries}
    claimed = [r for r in ml_table if r["p_j_claimed_host_present"]]
    agg["ml_claimed_host_count"] = len(claimed)
    agg["ml_claimed_variants"] = sorted({r["variant"] for r in claimed})
    agg["ml_unclaimed"] = [{"id": r["id"], "variant": r["variant"]}
                           for r in ml_table if not r["p_j_claimed_host_present"]]
    reasons = {}
    for r in audit_entries:
        reasons[r["reason"]] = reasons.get(r["reason"], 0) + 1
    agg["reason_counts"] = reasons
    out["aggregates"] = agg
    out["task5_claims_check"] = {
        "376_excluded": agg["excluded"] == 376,
        "7_pycs": agg["distinct_pyc"] == 7,
        "6_fail_1_ok_bank": (agg["probes_fail_bank"] == 6 and agg["probes_ok_bank"] == 1),
        "ml_10_eq_9_claimed_plus_1": (agg["module_level"] == 10 and
                                      agg["ml_claimed_host_count"] == 9 and
                                      len(agg["ml_unclaimed"]) == 1 and
                                      agg["ml_unclaimed"][0]["id"] == "JS-DECORATOR-009"),
        "claimed_4import_3deco_2try": (
            sum(1 for r in claimed if r["variant"].startswith("import-")) == 4 and
            sum(1 for r in claimed if r["variant"].startswith("deco-")) == 3 and
            sum(1 for r in claimed if r["variant"].startswith("try-")) == 2),
        "non_ml_366_eq_355_blocked_plus_11_aes": (
            agg["non_module_level"] == 366 and
            agg["non_module_on_blocked_pycs"] == 355 and
            agg["non_module_no_dedicated"] == 11),
        "dedicated_364": agg["dedicated_total"] == 364,
        "no_dedicated_12_aes": (agg["no_dedicated_total"] == 12 and
                                all(i.startswith("JS-DECORATOR-")
                                    for i in agg["no_dedicated_ids"])),
        "closable_0": agg["closable_now"] == 0,
        "reasons_364_11_1": (reasons.get("pyc_import_blocked") == 364 and
                             reasons.get("host_specific_call_witness_required") == 11 and
                             reasons.get("p_j_lacks_claimed_host") == 1),
    }

    # ---------- 3. staged dedicated probes: byte-identity vs source pyc ----------
    staged = {
        "tiu": (os.path.join(ATT, "test_repros", "round6",
                             "rec1_tiu_trade_info_utils.pyc"),
                "site-packages/IQCommon/util/trade_info_utils.pyc"),
        "tlb_r6": (os.path.join(ATT, "test_repros", "round6",
                                "rec1_tlb_trade_live_broker.pyc"),
                   "site-packages/IQEngine/plugins/plugin_system_trade/trade_live_broker.pyc"),
        "tlb_r7": (os.path.join(ATT, "test_repros", "round7",
                                "rec1_tlb_trade_live_broker.pyc"),
                   "site-packages/IQEngine/plugins/plugin_system_trade/trade_live_broker.pyc"),
        "sched": (os.path.join(ATT, "test_repros", "round6",
                               "rec1_sched_scheduler.pyc"),
                  "site-packages/IQEngine/utils/scheduler.pyc"),
        "qh": (os.path.join(ATT, "test_repros", "round6",
                            "rec1_qh_quote_handler.pyc"),
               "site-packages/fly/data/quote_handler.pyc"),
        "fn": (os.path.join(ATT, "test_repros", "round7",
                            "rec1_fn_function.pyc"),
               "site-packages/IQEngine/plugins/plugin_system_trade/function.pyc"),
        "live": (os.path.join(ATT, "test_repros", "round6",
                              "rec1_live_live.pyc"),
                 "site-packages/IQEngine/plugins/plugin_system_simulation/live.pyc"),
    }
    staged_rows = []
    for name, (staged_path, src_rel) in staged.items():
        exists = os.path.isfile(staged_path)
        s_sha = sha256_file(staged_path) if exists else None
        staged_rows.append({
            "probe": name,
            "staged_path": os.path.relpath(staged_path, ROOT),
            "staged_exists": exists,
            "staged_sha256": s_sha,
            "source_pyc": src_rel,
            "source_sha256": pyc_sha_actual.get(src_rel),
            "byte_identical": exists and s_sha == pyc_sha_actual.get(src_rel),
        })
    out["staged_probes"] = staged_rows
    out["staged_all_byte_identical"] = all(r["byte_identical"] for r in staged_rows)

    # ---------- 4. r225 fresh outputs reproduce the same ledger ----------
    out["runA_entry_ids_equal_bank"] = (
        [r["id"] for r in run_a["entries"]] == audit_ids)
    out["runA_dedicated_flags_equal_bank"] = (
        [r["dedicated_probe"] for r in run_a["entries"]] ==
        [r["dedicated_probe"] for r in audit_entries])
    out["runA_reasons_equal_bank"] = (
        [r["reason"] for r in run_a["entries"]] ==
        [r["reason"] for r in audit_entries])
    out["probe_rerun_status_by_pyc"] = {
        p: r["status"] for p, r in probes_new["probes"].items()}
    out["probe_rerun_6fail_1ok"] = (
        sum(1 for r in probes_new["probes"].values() if r["status"] == "FAIL") == 6 and
        sum(1 for r in probes_new["probes"].values() if r["status"] == "OK") == 1)

    out_path = sys.argv[1] if len(sys.argv) > 1 else None
    text = json.dumps(out, ensure_ascii=False, indent=1)
    if out_path:
        with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text + "\n")
        print("[three-lists] wrote %s" % out_path)
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
