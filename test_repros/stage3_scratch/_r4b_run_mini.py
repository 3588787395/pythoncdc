# -*- coding: utf-8 -*-
"""R4b mini-chain judge runner + EXTENDED_ARG digest.

Runs the official judge (rule_proof_check) over the R4b mini jspace, then
prints the guard-4 target digest (EXTENDED_ARG focus).

Usage:
  D:/Python/python.exe -X utf8 test_repros/stage3_scratch/_r4b_run_mini.py
"""
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PY = r"D:/Python/python.exe"

MINI_JS = "test_repros/stage3_scratch/_r4b_mini1_jspace.json"
MINI_REC = "test_repros/stage3_scratch/_r4b_mini1_records.json"
MINI_MAN = "test_repros/stage3_scratch/_r4b_mini1_manifest.json"

TARGETS = {
    "RULE-9b74da19b3e2": "EXTENDED_ARG",
    "RULE-bed4750b6923": "SETUP_ANNOTATIONS",
    "RULE-1dc9e2f98754": "Slice",
    "RULE-097f2c50ba6b": "UNARY_INVERT",
    "RULE-938087af729e": "__NESTED_FUNC__",
    "RULE-aca0cb9d01d5": "_kop_names",
    "RULE-1ebd3fdc3786": "_pre_store_ops",
    "RULE-d0e49b29cc07": "_TRUE_POLARITY",
    "RULE-e4932ccfc508": "_b68_machinery",
    "RULE-0453cb2cf048": "YieldFrom",
    "RULE-b620fe7fb512": "LOAD_CLASSDEREF",
    "RULE-4773744d80c4": "<lambda>",
    "RULE-d46e58a97d98": "Iter",
    "RULE-4743f0da62f0": "_b113_stop_ops",
    "RULE-2b6f0dcd703d": "RETURN_VALUE(canary)",
    "RULE-e7701666d7b5": "RESUME(canary)",
    "RULE-ed5bec7d7a05": "LOAD_CONST(canary)",
}


def run_judge():
    cmd = [
        PY, "-X", "utf8", "tools/completeness/rule_proof_check.py",
        "--universe", ".trae/specs/achieve-any-syntax-completeness/rounds/round13/rows/universe_v6_rebased.json",
        "--manifest", ".trae/specs/achieve-any-syntax-completeness/rounds/round13/jspace_v3/fresh/gate_g4/manifest_v3.json",
        "--traces", ".trae/specs/achieve-any-syntax-completeness/rounds/round13/jspace_v3/fresh/gate_g4/traces_v4.json",
        "--jspace", MINI_JS, "--out", MINI_REC, "--manifest-out", MINI_MAN,
        "--counting", "b1", "--also-legacy", "--structural-negative",
    ]
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    print("judge exit:", r.returncode)
    tail = (r.stdout or "").strip().splitlines()[-15:]
    print("--- stdout tail ---")
    print("\n".join(tail))
    if (r.stderr or "").strip():
        print("--- stderr tail ---")
        print("\n".join(r.stderr.strip().splitlines()[-8:]))
    return r.returncode


def digest():
    with open(os.path.join(ROOT, MINI_REC), encoding="utf-8-sig") as f:
        rec = json.load(f)
    runs = rec.get("runs", {})
    print("RUNS: distinct_pyc_runs=%s run_failures=%s partial_run_failures=%s parse_errors=%s"
          % (runs.get("distinct_pyc_runs"), runs.get("run_failures"),
             runs.get("partial_run_failures"), runs.get("parse_errors")))
    prf = runs.get("partial_run_failures")
    if prf:
        print("PARTIAL detail:", json.dumps(prf, ensure_ascii=False)[:1500])
    by_id = {x["rule_id"]: x for x in rec["rules"]}
    for rid, label in TARGETS.items():
        r2 = by_id.get(rid)
        if r2 is None:
            print("!! %s (%s) missing" % (label, rid))
            continue
        m = r2.get("measurement", {})
        we = r2.get("witness_evidence") or {}
        pos = we.get("positive") or {}
        mp = r2.get("member_projection") or {}
        print("%-20s status=%-7s evals=%-4s t=%-4s f=%-3s reach=%-2s wT=%-2s so=%-5s pos=%s"
              % (label, r2["status"], m.get("predicate_evaluations"),
                 m.get("true_evaluations"), m.get("false_evaluations"),
                 m.get("pyc_runs_reaching_site"), m.get("pyc_runs_with_true"),
                 r2.get("symbol_observed"),
                 ",".join(r2.get("witnesses", {}).get("positive") or []) or "-"))
        if mp:
            print("    member: true=%s evals_at_true_guard=%s evals=%s so=%s"
                  % (mp.get("true"), mp.get("evaluations_at_true_guard"),
                     mp.get("evals"), mp.get("symbol_observed")))
        if pos:
            print("    pos: entry=%s pyc=%s anchor=%s line=%s observed=%r"
                  % (pos.get("entry"), pos.get("pyc"), pos.get("anchor"),
                     pos.get("line"), pos.get("observed_value")))
            ev = pos.get("evidence") or []
            for e in ev[:4]:
                print("      ev: anchor=%s code_object=%s offset=%s observed=%r"
                      % (e.get("anchor"), e.get("code_object"),
                         e.get("bytecode_offset"), e.get("observed_value")))


if __name__ == "__main__":
    rc = run_judge()
    digest()
    sys.exit(rc)
