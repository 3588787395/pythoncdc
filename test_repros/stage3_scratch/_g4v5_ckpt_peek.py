#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Peek at traces_v5 checkpoint progress: run count, timings, slowest runs."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(HERE)))
CKPT = os.path.join(ROOT, ".trae", "specs",
                    "achieve-any-syntax-completeness", "rounds", "round13",
                    "jspace_v3", "fresh", "gate_g4", "traces_v5_checkpoint.jsonl")

runs = []
if os.path.isfile(CKPT):
    with open(CKPT, "r", encoding="utf-8") as fh:
        for line in fh:
            if '"kind":"run"' in line:
                runs.append(json.loads(line))
print("run lines so far: %d / 207" % len(runs))
if runs:
    ts = [r["timing"] for r in runs]
    print("sum timing: %.1fs  max: %.2fs  mean: %.2fs" % (sum(ts), max(ts),
                                                          sum(ts) / len(ts)))
    slow = sorted(runs, key=lambda r: -r["timing"])[:5]
    print("slowest 5:", [(r["pyc"].split("/")[-1], r["timing"]) for r in slow])
    cls = {}
    for r in runs:
        cls[r["class"]] = cls.get(r["class"], 0) + 1
    print("classes:", cls)
sys.exit(0)
