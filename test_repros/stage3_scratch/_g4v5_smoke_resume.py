#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Smoke B for trace_g4_v5: simulate a crash after the first 2 run lines
(truncate the checkpoint), rerun, and verify resume equivalence -- records
and every deterministic payload/inventory field must match smoke run A."""
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(HERE)))
G4 = os.path.join(ROOT, ".trae", "specs", "achieve-any-syntax-completeness",
                  "rounds", "round13", "jspace_v3", "fresh", "gate_g4")
OUT = os.path.join(HERE, "_g4v5_smoke_out")
CKPT = os.path.join(OUT, "ckpt.jsonl")
PY = r"D:/Python/python.exe"

with open(CKPT, "r", encoding="utf-8") as fh:
    lines = fh.read().splitlines()
run_idx = [i for i, l in enumerate(lines) if '"kind":"run"' in l]
assert len(run_idx) == 3, run_idx
keep = lines[:run_idx[2]]          # header + import + first 2 run lines
with open(CKPT, "w", encoding="utf-8", newline="\n") as fh:
    fh.write("\n".join(keep) + "\n")
print("truncated checkpoint to %d lines (dropped last run line)" % len(keep))

cmd = [PY, "-X", "utf8",
       os.path.join(G4, "trace_g4_v5.py"),
       "--universe", os.path.join(ROOT, ".trae", "specs",
                                  "achieve-any-syntax-completeness", "rounds",
                                  "round13", "rows", "universe_v6_rebased.json"),
       "--jspace", os.path.join(HERE, "_g4v5_smoke_jspace.json"),
       "--traces-v4", os.path.join(G4, "traces_v4.json"),
       "--out", os.path.join(OUT, "traces_v5_b.json"),
       "--inventory-out", os.path.join(OUT, "trace_inventory_v5_b.json"),
       "--checkpoint", CKPT]
r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True,
                   encoding="utf-8", errors="replace")
print(r.stdout.strip())
if r.returncode != 0:
    print(r.stderr)
    sys.exit("smoke B rerun failed")

with open(os.path.join(OUT, "traces_v5.json"), "r", encoding="utf-8") as fh:
    a = json.load(fh)
with open(os.path.join(OUT, "traces_v5_b.json"), "r", encoding="utf-8") as fh:
    b = json.load(fh)

problems = []
if a["records"] != b["records"]:
    problems.append("records differ")
for key in ("tool", "version", "note", "universe", "universe_rules", "jspace",
            "inputs", "pipelines", "v8_judge_run_alignment",
            "comparison_with_traces_v4"):
    if a[key] != b[key]:
        problems.append("payload key differs: %s" % key)
sa, sb = a["summary"], b["summary"]
for key in sa:
    if key in ("resume", "runtime_seconds_pipeline", "elapsed_seconds_this_process"):
        continue
    if sa[key] != sb[key]:
        problems.append("summary key differs: %s: %r vs %r" % (key, sa[key], sb[key]))
print("resume restored_runs(B) =", sb["resume"]["restored_runs"],
      "new_runs(B) =", sb["resume"]["new_runs_this_process"])
with open(os.path.join(OUT, "trace_inventory_v5.json"), "r", encoding="utf-8") as fh:
    ia = json.load(fh)
with open(os.path.join(OUT, "trace_inventory_v5_b.json"), "r", encoding="utf-8") as fh:
    ib = json.load(fh)
if ia != ib:
    problems.append("inventory differs")
    ka, kb = set(json.dumps(ia["files"], sort_keys=True)), set(json.dumps(ib["files"], sort_keys=True))
    # locate first differing file for debugging
    for f in sorted(set(ia["files"]) | set(ib["files"])):
        if ia["files"].get(f) != ib["files"].get(f):
            problems.append("  first differing file: %s" % f)
            break

if problems:
    print("RESUME EQUIVALENCE: FAIL")
    for p in problems:
        print(" -", p)
    sys.exit(1)
print("RESUME EQUIVALENCE: OK (records, summary, comparison, inventory all equal)")
