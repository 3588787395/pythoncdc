# -*- coding: utf-8 -*-
"""G1 recheck r225 (_g1re_compare.py): key-by-key comparison of audit reruns vs bank.

Read-only w.r.t. all banked artifacts. Compares:
  bank  = .trae/specs/achieve-any-syntax-completeness/rounds/round13/jspace_v3/fresh/REAL_PACKAGE_AUDIT.json
  runA  = .../fresh/REAL_PACKAGE_AUDIT_R224RECHECK.json   (fresh --out, no --run-probes, deps="")
  runB  = test_repros/stage3_scratch/_g1re_seeded_bankcopy.json (seeded from bank, reuse archived probes)

Prints structural diffs as JSON-path lists plus compact fact tables for the report.
"""
import collections
import json
import os
import sys

ROOT = r"F:\Downloads\pythoncdc-main"
FRESH = os.path.join(ROOT, ".trae", "specs", "achieve-any-syntax-completeness",
                     "rounds", "round13", "jspace_v3", "fresh")
SCRATCH = os.path.join(ROOT, "test_repros", "stage3_scratch")


def load(path):
    with open(path, "r", encoding="utf-8-sig") as fh:
        return json.load(fh)


def brief(value, maxlen=120):
    text = json.dumps(value, ensure_ascii=False, sort_keys=True)
    if len(text) > maxlen:
        text = text[:maxlen] + "...<%d chars>" % len(text)
    return text


def walk(a, b, path, diffs):
    if type(a) is not type(b):
        diffs.append([path, "type_mismatch", brief(a), brief(b)])
        return
    if isinstance(a, dict):
        for key in a.keys():
            if key not in b:
                diffs.append([path + "." + key, "missing_in_new", brief(a[key]), "<absent>"])
            else:
                walk(a[key], b[key], path + "." + key, diffs)
        for key in b.keys():
            if key not in a:
                diffs.append([path + "." + key, "extra_in_new", "<absent>", brief(b[key])])
        return
    if isinstance(a, list):
        if len(a) != len(b):
            diffs.append([path, "list_length", len(a), len(b)])
        for idx in range(min(len(a), len(b))):
            walk(a[idx], b[idx], "%s[%d]" % (path, idx), diffs)
        return
    if a != b:
        diffs.append([path, "value_mismatch", brief(a), brief(b)])


def top_key_order(doc):
    return list(doc.keys())


def reason_counts(rows):
    return dict(sorted(collections.Counter(row.get("reason") for row in rows).items()))


def main():
    bank = load(os.path.join(FRESH, "REAL_PACKAGE_AUDIT.json"))
    runA = load(os.path.join(FRESH, "REAL_PACKAGE_AUDIT_R224RECHECK.json"))
    runB = load(os.path.join(SCRATCH, "_g1re_seeded_bankcopy.json"))

    out = {}

    # --- key order ---
    out["top_key_order_bank"] = top_key_order(bank)
    out["top_key_order_runA_equal"] = top_key_order(runA) == top_key_order(bank)
    out["top_key_order_runB_equal"] = top_key_order(runB) == top_key_order(bank)

    # --- structural diffs ---
    for label, doc in (("runA", runA), ("runB", runB)):
        diffs = []
        walk(bank, doc, "$", diffs)
        grouped = collections.Counter(d[1] for d in diffs)
        out["diffs_%s_count" % label] = len(diffs)
        out["diffs_%s_kinds" % label] = dict(sorted(grouped.items()))
        # collapse indexed paths: $ summary.pyc_ok etc; $ pycs[3].probe; $ entries[i].reason
        collapsed = collections.Counter()
        for path, kind, _, _ in diffs:
            collapsed["%s|%s" % (kind, path)] += 1
        out["diffs_%s_collapsed" % label] = dict(sorted(collapsed.items()))
        # full detail for diffs outside the probes-derived families
        detail = [d for d in diffs
                  if not (d[0].startswith("$.probes.") or ".probe" in d[0]
                          or d[0].startswith("$.entries[") or d[0].startswith("$.module_level["))]
        out["diffs_%s_detail_non_probe" % label] = detail
        # entry-level reason diffs detail (id + old/new)
        entry_reason = []
        for d in diffs:
            if d[0].startswith("$.entries[") and d[0].endswith(".reason"):
                idx = int(d[0].split("[")[1].split("]")[0])
                entry_reason.append([bank["entries"][idx].get("id"), d[2], d[3]])
            if d[0].startswith("$.module_level[") and d[0].endswith(".reason"):
                idx = int(d[0].split("[")[1].split("]")[0])
                entry_reason.append([bank["module_level"][idx].get("id"), d[2], d[3]])
        out["diffs_%s_reason_rows" % label] = entry_reason

    # --- summary blocks side by side ---
    out["summary_bank"] = bank["summary"]
    out["summary_runA"] = runA["summary"]
    out["summary_runB"] = runB["summary"]
    out["readings_bank"] = bank["readings"]
    out["readings_runA_equal"] = runA["readings"] == bank["readings"]
    out["readings_runB_equal"] = runB["readings"] == bank["readings"]
    out["conclusion_runA_equal"] = runA["conclusion"] == bank["conclusion"]
    out["conclusion_runB_equal"] = runB["conclusion"] == bank["conclusion"]
    out["deps_bank"] = bank["deps"]
    out["deps_runA"] = runA["deps"]
    out["deps_runB"] = runB["deps"]
    out["packages_bank"] = bank["packages"]
    out["packages_runA"] = runA["packages"]
    out["packages_runB"] = runB["packages"]

    # --- probes status table ---
    def probe_table(doc):
        table = {}
        for pyc, record in (doc.get("probes") or {}).items():
            table[pyc] = None if record is None else (
                record.get("status"), record.get("exit_code"),
                record.get("error_type"), record.get("first_line"))
        return table
    out["probes_bank"] = probe_table(bank)
    out["probes_runA"] = probe_table(runA)
    out["probes_runB"] = probe_table(runB)

    # --- pyc fact table (from bank; shas re-verified separately by _g1re_env_matrix.py) ---
    pyc_facts = []
    for row in bank["pycs"]:
        pyc_facts.append({
            "pyc": row["pyc"], "size": row["size"], "sha256": row["sha256"],
            "entries": row["entries"],
            "dedicated": row["dedicated_probe_entries"],
            "no_dedicated": row["no_dedicated_probe_entries"],
            "p_j": row["p_j"], "p_j_sha256": row["p_j_sha256"],
        })
    out["pyc_facts_bank"] = pyc_facts

    # --- module-level rows (bank) ---
    out["module_level_bank"] = [
        {"id": r["id"], "pyc": r["pyc"], "form": r["form"], "variant": r["variant"],
         "reason": r["reason"], "claimed": r["p_j_claimed_host_present"],
         "dedicated_probe": r["dedicated_probe"]}
        for r in bank["module_level"]]

    # --- reason counts ---
    out["reason_counts_bank"] = reason_counts(bank["entries"])
    out["reason_counts_runA"] = reason_counts(runA["entries"])
    out["reason_counts_runB"] = reason_counts(runB["entries"])

    # --- aes_encrypt entry rows (bank) ---
    out["aes_encrypt_entries_bank"] = [
        {"id": r["id"], "host": r["host"], "variant": r["variant"], "reason": r["reason"],
         "dedicated_probe": r["dedicated_probe"]}
        for r in bank["entries"] if r["pyc"].endswith("fly/common/aes_encrypt.pyc")]

    out_path = sys.argv[1] if len(sys.argv) > 1 else None
    if out_path:
        with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(out, fh, ensure_ascii=False, indent=1)
            fh.write("\n")
        print("[compare] wrote %s (%d keys)" % (out_path, len(out)))
    else:
        json.dump(out, sys.stdout, ensure_ascii=False, indent=1)
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
