#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build a tiny smoke jspace for trace_g4_v5: all entries of 3 pycs, one of
which (test_repros/round13_b1/n23_attr_store.pyc) is a known legacy_v2
partial failure in the banked v8 judge run, so the partial-failure path is
exercised too."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(HERE)))

with open(os.path.join(HERE, "judgment_space_stage3_b1_v8.json"), "r",
          encoding="utf-8-sig") as fh:
    js = json.load(fh)

entries = js.get("entries") or []
pycs = []
for e in entries:
    p = str(e.get("pyc") or "").replace("\\", "/")
    if p and p not in pycs:
        pycs.append(p)
target = "test_repros/round13_b1/n23_attr_store.pyc"
chosen = [target]
for p in sorted(pycs):
    if p not in chosen and len(chosen) < 3:
        chosen.append(p)

sub = [e for e in entries if str(e.get("pyc") or "").replace("\\", "/") in chosen]
out = dict(js)
out["entries"] = sub
dest = os.path.join(HERE, "_g4v5_smoke_jspace.json")
with open(dest, "w", encoding="utf-8", newline="\n") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
print("chosen pycs:")
for p in chosen:
    print("  ", p, sum(1 for e in sub if str(e.get("pyc") or "").replace("\\", "/") == p),
          "entries")
print("total entries:", len(sub))
print("wrote", dest)
