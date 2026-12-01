#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Smoke C for trace_g4_v5: append a partial (crash-truncated) last line to
the checkpoint, rerun, and verify the partial tail is dropped and the output
is still identical (all 3 runs restored, 0 new)."""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(HERE)))
G4 = os.path.join(ROOT, ".trae", "specs", "achieve-any-syntax-completeness",
                  "rounds", "round13", "jspace_v3", "fresh", "gate_g4")
OUT = os.path.join(HERE, "_g4v5_smoke_out")
CKPT = os.path.join(OUT, "ckpt.jsonl")
PY = r"D:/Python/python.exe"

with open(CKPT, "a", encoding="utf-8", newline="\n") as fh:
    fh.write('{"kind":"run","pyc":"test_repros/round13_b1/n23_att')   # no newline, invalid tail
print("appended crash-truncated tail to checkpoint")

cmd = [PY, "-X", "utf8",
       os.path.join(G4, "trace_g4_v5.py"),
       "--universe", os.path.join(ROOT, ".trae", "specs",
                                  "achieve-any-syntax-completeness", "rounds",
                                  "round13", "rows", "universe_v6_rebased.json"),
       "--jspace", os.path.join(HERE, "_g4v5_smoke_jspace.json"),
       "--traces-v4", os.path.join(G4, "traces_v4.json"),
       "--out", os.path.join(OUT, "traces_v5_c.json"),
       "--inventory-out", os.path.join(OUT, "trace_inventory_v5_c.json"),
       "--checkpoint", CKPT]
r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True,
                   encoding="utf-8", errors="replace")
print(r.stdout.strip())
if r.returncode != 0:
    print(r.stderr)
    sys.exit("smoke C rerun failed")

with open(os.path.join(OUT, "traces_v5.json"), "r", encoding="utf-8") as fh:
    a = json.load(fh)
with open(os.path.join(OUT, "traces_v5_c.json"), "r", encoding="utf-8") as fh:
    c = json.load(fh)

problems = []
if a["records"] != c["records"]:
    problems.append("records differ")
if a["comparison_with_traces_v4"] != c["comparison_with_traces_v4"]:
    problems.append("comparison differs")
sa, sc = a["summary"], c["summary"]
for key in sa:
    if key in ("resume", "runtime_seconds_pipeline", "elapsed_seconds_this_process"):
        continue
    if sa[key] != sc[key]:
        problems.append("summary key differs: %s" % key)
print("resume restored_runs(C) =", sc["resume"]["restored_runs"],
      "new_runs(C) =", sc["resume"]["new_runs_this_process"])
with open(os.path.join(OUT, "trace_inventory_v5.json"), "r", encoding="utf-8") as fh:
    ia = json.load(fh)
with open(os.path.join(OUT, "trace_inventory_v5_c.json"), "r", encoding="utf-8") as fh:
    ic = json.load(fh)
if ia != ic:
    problems.append("inventory differs")
if problems:
    print("TRUNCATED-TAIL EQUIVALENCE: FAIL")
    for p in problems:
        print(" -", p)
    sys.exit(1)
print("TRUNCATED-TAIL EQUIVALENCE: OK")
