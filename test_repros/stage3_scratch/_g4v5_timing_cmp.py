#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Compare trace_g4_v5 per-pyc run timings against the per-pyc timings the
banked v8 judge run recorded (proof_records runs block), for the pycs the
tracer has already completed."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(HERE)))
G4 = os.path.join(ROOT, ".trae", "specs",
                  "achieve-any-syntax-completeness", "rounds", "round13",
                  "jspace_v3", "fresh", "gate_g4")
CKPT = os.path.join(G4, "traces_v5_checkpoint.jsonl")

with open(os.path.join(HERE, "proof_records_stage3_b1_v8.json"), "r",
          encoding="utf-8-sig") as fh:
    judge = json.load(fh)
runs = judge.get("runs") or {}
print("judge runs block keys:", list(runs)[:8] if isinstance(runs, dict) else type(runs))

timing = runs.get("run_timing") if isinstance(runs, dict) else None
if timing is None:
    # look for nested timing structures
    for k, v in (runs.items() if isinstance(runs, dict) else []):
        print("  %s: %s" % (k, (list(v)[:5] if isinstance(v, dict) else v)))
    raise SystemExit("no run_timing found")

mine = []
with open(CKPT, "r", encoding="utf-8") as fh:
    for line in fh:
        if '"kind":"run"' in line:
            rec = json.loads(line)
            p = rec["pyc"]
            jt = timing.get(p)
            mine.append((p, rec["timing"], jt, rec["class"]))

print("%-58s %10s %10s" % ("pyc", "v5_tracer", "v8_judge"))
tot5 = totj = 0.0
for p, t5, tj, cls in sorted(mine, key=lambda x: -x[1]):
    tot5 += t5
    totj += tj or 0.0
    print("%-58s %10.2f %10s %s" % (p, t5, ("%.2f" % tj) if tj else "-", cls))
print("TOTAL v5=%d pycs: %.1fs   judge(same pycs)=%.1fs   ratio=%.1fx"
      % (len(mine), tot5, totj, (tot5 / totj) if totj else 0))
