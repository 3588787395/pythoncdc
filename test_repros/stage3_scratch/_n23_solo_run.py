"""N23 solo-probe experiment.

Isolates ONE N23 probe entry into its own mini jspace (all other fields cloned
from the 13-entry probe jspace), re-runs rule_proof_check with identical flags,
and prints a digest for the 22 tracked rules. Purpose: find what fires the
store-family guard in runs whose pyc contains no store-family opcodes at all
(store-free probes), and confirm canary cleanliness in isolation.

Usage:
  D:/Python/python.exe -X utf8 test_repros/stage3_scratch/_n23_solo_run.py E
"""

import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCRATCH = os.path.join(ROOT, "test_repros", "stage3_scratch")
JS = os.path.join(SCRATCH, "_n23_probe_jspace.json")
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


def main():
    letter = sys.argv[1].upper()
    with open(JS, "r", encoding="utf-8") as f:
        doc = json.load(f)
    entry = None
    for e in doc["entries"]:
        if e["id"] == f"JS-B1-N23{letter}":
            entry = e
            break
    if entry is None:
        print(f"entry JS-B1-N23{letter} not found")
        return 1
    solo = dict(doc)
    solo["entries"] = [entry]
    solo["n23_probe"] = dict(doc.get("n23_probe") or {})
    solo["n23_probe"]["solo"] = f"isolated single-entry rerun of JS-B1-N23{letter}"
    js_path = os.path.join(SCRATCH, f"_n23_solo_{letter.lower()}_jspace.json")
    rec_path = os.path.join(SCRATCH, f"_n23_solo_{letter.lower()}_records.json")
    man_path = os.path.join(SCRATCH, f"_n23_solo_{letter.lower()}_manifest.json")
    with open(js_path, "w", encoding="utf-8") as f:
        json.dump(solo, f, ensure_ascii=False, indent=1)
        f.write("\n")

    cmd = [
        PY, "-X", "utf8", "tools/completeness/rule_proof_check.py",
        "--universe", ".trae/specs/achieve-any-syntax-completeness/rounds/round13/rows/universe_v6_rebased.json",
        "--manifest", ".trae/specs/achieve-any-syntax-completeness/rounds/round13/jspace_v3/fresh/gate_g4/manifest_v3.json",
        "--traces", ".trae/specs/achieve-any-syntax-completeness/rounds/round13/jspace_v3/fresh/gate_g4/traces_v4.json",
        "--jspace", os.path.relpath(js_path, ROOT).replace("\\", "/"),
        "--out", os.path.relpath(rec_path, ROOT).replace("\\", "/"),
        "--manifest-out", os.path.relpath(man_path, ROOT).replace("\\", "/"),
        "--counting", "b1", "--also-legacy", "--structural-negative",
    ]
    print("CMD:", " ".join(cmd))
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    print("exit:", r.returncode)
    print("--- stdout ---")
    print(r.stdout)
    print("--- stderr ---")
    print(r.stderr)

    with open(rec_path, "r", encoding="utf-8") as f:
        rec = json.load(f)
    runs = rec.get("runs", {})
    print("RUNS: run_failures=%s partial_run_failures=%s parse_errors=%s" % (
        runs.get("run_failures"), runs.get("partial_run_failures"),
        runs.get("parse_errors")))
    by_id = {x["rule_id"]: x for x in rec["rules"]}
    for rid, label in TARGETS.items():
        r2 = by_id.get(rid)
        if r2 is None:
            print(f"!! {rid} missing")
            continue
        m = r2.get("measurement", {})
        we = r2.get("witness_evidence") or {}
        pos = we.get("positive") or {}
        neg = we.get("negative") or {}
        mp = r2.get("member_projection") or {}
        print(f"{label:24s} status={r2['status']:6s} "
              f"evals={m.get('predicate_evaluations')} true={m.get('true_evaluations')} "
              f"false={m.get('false_evaluations')} "
              f"runs(reach/true/false_only)={m.get('pyc_runs_reaching_site')}/"
              f"{m.get('pyc_runs_with_true')}/{m.get('pyc_runs_false_only')} "
              f"wp={r2.get('witnesses', {}).get('positive')} "
              f"wn={r2.get('witnesses', {}).get('negative')}")
        if pos:
            print(f"    pos: {pos.get('file')}:{pos.get('line')} observed={pos.get('observed_value')} "
                  f"result={pos.get('predicate_result')} co={pos.get('code_object')}")
        if neg:
            print(f"    neg: {neg.get('file')}:{neg.get('line')} observed={neg.get('observed_value')} "
                  f"result={neg.get('predicate_result')} structural={neg.get('structural_negative')}")
        if mp:
            print(f"    member_projection: true={mp.get('true')} evals_at_true_guard={mp.get('evaluations_at_true_guard')} "
                  f"symbol_observed={mp.get('symbol_observed')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
