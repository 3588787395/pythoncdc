# -*- coding: utf-8 -*-
"""N23-R2 judge runner + digest.

Merged mode (no args): run rule_proof_check over the 20-entry mini-2 J-space
and print the 22-rule digest.
Solo mode (entry id arg): isolate ONE entry into its own J-space, re-run with
identical flags, print the same digest.

Usage:
  D:/Python/python.exe -X utf8 test_repros/stage3_scratch/_n23r2_run.py
  D:/Python/python.exe -X utf8 test_repros/stage3_scratch/_n23r2_run.py JS-B1-N23R2A
"""
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCRATCH = os.path.join(ROOT, "test_repros", "stage3_scratch")
JS = os.path.join(SCRATCH, "_n23r2_jspace.json")
PY = r"D:/Python/python.exe"

TARGETS = {
    "RULE-e77fbe9ddbee": "STORE_GLOBAL",
    "RULE-840c719d57c6": "STORE_NAME",
    "RULE-6997aa6c7097": "STORE_SUBSCR",
    "RULE-e950c889b956": "_BIND_STORE_OPS",
    "RULE-60c852acef19": "_STORE_CHK",
    "RULE-1dd012303932": "_STORE_CHK_B56",
    "RULE-31256e3fd90e": "_STORE_OPS_R2P02",
    "RULE-ab1d4cc5ec5e": "_STORE_TYPES_R61",
    "RULE-572fd2eb12b9": "_STORE_TYPES_R61_chk",
    "RULE-103bb62f62c8": "_frame_heads",
    "RULE-08253d92ea26": "_store_ops",
    "RULE-e4ed34fb8c7f": "_store_ops_set",
    "RULE-a8dffc095ffd": "attr",
    "RULE-b0bb824910b4": "return",
    "RULE-bfc679b49338": "_B54_LOADISH_OPS",
    "RULE-87685c80e83d": "CACHE",
    "RULE-db3c378f2dad": "STORE_ATTR",
    "RULE-5949b5021f68": "STORE_DEREF",
    "RULE-4f50e56b6e25": "STORE_FAST",
    "RULE-2b6f0dcd703d": "RETURN_VALUE(canary)",
    "RULE-e7701666d7b5": "RESUME(canary)",
    "RULE-ed5bec7d7a05": "LOAD_CONST(canary)",
}


def digest(rec_path):
    with open(rec_path, "r", encoding="utf-8") as f:
        rec = json.load(f)
    runs = rec.get("runs", {})
    print("RUNS: run_failures=%s partial_run_failures=%s parse_errors=%s" % (
        runs.get("run_failures"), runs.get("partial_run_failures"),
        runs.get("parse_errors")))
    prf = runs.get("partial_run_failures")
    if prf:
        print("PARTIAL_RUN_FAILURES detail (first 3000 chars):")
        print(json.dumps(prf, ensure_ascii=False, indent=1)[:3000])
    by_id = {x["rule_id"]: x for x in rec["rules"]}
    for rid, label in TARGETS.items():
        r2 = by_id.get(rid)
        if r2 is None:
            print("!! %s (%s) missing" % (label, rid))
            continue
        m = r2.get("measurement", {})
        we = r2.get("witness_evidence") or {}
        pos = we.get("positive") or {}
        neg = we.get("negative") or {}
        mp = r2.get("member_projection") or {}
        print("%-22s status=%-6s evals=%-5s true=%-5s false=%-5s runs(r/t/f)=%s/%s/%s wp=%s wn=%s" % (
            label, r2["status"], m.get("predicate_evaluations"),
            m.get("true_evaluations"), m.get("false_evaluations"),
            m.get("pyc_runs_reaching_site"), m.get("pyc_runs_with_true"),
            m.get("pyc_runs_false_only"),
            r2.get("witnesses", {}).get("positive"),
            r2.get("witnesses", {}).get("negative")))
        if mp:
            print("    member: true=%s evals_at_true_guard=%s evals=%s so=%s" % (
                mp.get("true"), mp.get("evaluations_at_true_guard"),
                mp.get("evaluations"), mp.get("symbol_observed")))
        if pos:
            print("    pos: %s:%s %s result=%s" % (
                pos.get("file"), pos.get("line"), pos.get("observed_value"),
                pos.get("predicate_result")))
        if neg:
            print("    neg: %s:%s %s result=%s structural=%s" % (
                neg.get("file"), neg.get("line"), neg.get("observed_value"),
                neg.get("predicate_result"), neg.get("structural_negative")))


def run_judge(js_rel, rec_rel, man_rel):
    cmd = [
        PY, "-X", "utf8", "tools/completeness/rule_proof_check.py",
        "--universe", ".trae/specs/achieve-any-syntax-completeness/rounds/round13/rows/universe_v6_rebased.json",
        "--manifest", ".trae/specs/achieve-any-syntax-completeness/rounds/round13/jspace_v3/fresh/gate_g4/manifest_v3.json",
        "--traces", ".trae/specs/achieve-any-syntax-completeness/rounds/round13/jspace_v3/fresh/gate_g4/traces_v4.json",
        "--jspace", js_rel, "--out", rec_rel, "--manifest-out", man_rel,
        "--counting", "b1", "--also-legacy", "--structural-negative",
    ]
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    print("CMD exit:", r.returncode)
    tail = (r.stdout or "").strip().splitlines()[-12:]
    print("--- stdout tail ---")
    print("\n".join(tail))
    if (r.stderr or "").strip():
        print("--- stderr tail ---")
        print("\n".join(r.stderr.strip().splitlines()[-8:]))
    return r.returncode


def main():
    arg = sys.argv[1] if len(sys.argv) > 1 else None
    with open(JS, "r", encoding="utf-8") as f:
        doc = json.load(f)
    if arg is None:
        js_rel = "test_repros/stage3_scratch/_n23r2_jspace.json"
        rec_rel = "test_repros/stage3_scratch/_n23r2_records.json"
        man_rel = "test_repros/stage3_scratch/_n23r2_manifest.json"
    else:
        entry = None
        for e in doc["entries"]:
            if e["id"] == arg:
                entry = e
                break
        if entry is None:
            print("entry not found:", arg)
            return 1
        stem = arg.replace("JS-B1-", "").lower()
        solo = dict(doc)
        solo["entries"] = [entry]
        js_path = os.path.join(SCRATCH, "_n23r2_solo_%s_jspace.json" % stem)
        with open(js_path, "w", encoding="utf-8") as f:
            json.dump(solo, f, ensure_ascii=False, indent=1)
            f.write("\n")
        js_rel = os.path.relpath(js_path, ROOT).replace("\\", "/")
        rec_rel = "test_repros/stage3_scratch/_n23r2_solo_%s_records.json" % stem
        man_rel = "test_repros/stage3_scratch/_n23r2_solo_%s_manifest.json" % stem
    print("=== JSPACE:", js_rel)
    rc = run_judge(js_rel, rec_rel, man_rel)
    if rc != 0:
        print("judge failed rc=%d" % rc)
        return rc
    print("=== DIGEST ===")
    digest(os.path.join(ROOT, rec_rel))
    return 0


if __name__ == "__main__":
    sys.exit(main())
