#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Standalone G4 check (a): rerun tools/completeness/rule_manifest.py --check
with the banked v8 inputs + traces_v4 and compare the JSON key-by-key against
the banked g4_check_rehearsal recorded in proof_records_stage3_b1_v8.json.

Expected (banked rehearsal): empty_cov=82, g4=FAIL, reason=mapping_or_proof_gap.
The judge pops "coverage" and adds "empty_cov_rules" + "note", so:
  - every key in the banked rehearsal except empty_cov_rules/note must match
    the standalone --json output exactly;
  - banked empty_cov_rules must equal the rules with empty coverage in the
    standalone "coverage" map;
  - standalone "coverage" must not be in the banked record (judge popped it).
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(HERE)))
PY = r"D:/Python/python.exe"
UNIVERSE = os.path.join(ROOT, ".trae", "specs",
                        "achieve-any-syntax-completeness", "rounds", "round13",
                        "rows", "universe_v6_rebased.json")
G4 = os.path.join(ROOT, ".trae", "specs",
                  "achieve-any-syntax-completeness", "rounds", "round13",
                  "jspace_v3", "fresh", "gate_g4")
TRACES = sys.argv[1] if len(sys.argv) > 1 else os.path.join(G4, "traces_v4.json")
TAG = sys.argv[2] if len(sys.argv) > 2 else "v4"

out_json = os.path.join(HERE, "_g4v5_check_%s_out.json" % TAG)
cmd = [PY, "-X", "utf8", os.path.join(ROOT, "tools", "completeness",
                                      "rule_manifest.py"), "--check",
       "--universe", UNIVERSE,
       "--manifest", os.path.join(HERE, "judgment_manifest_v8.json"),
       "--jspace", os.path.join(HERE, "judgment_space_stage3_b1_v8.json"),
       "--traces", TRACES,
       "--json", out_json]
print("CMD:", " ".join(cmd))
r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True,
                   encoding="utf-8", errors="replace")
print("exit:", r.returncode)
print(r.stdout.strip())
if r.stderr.strip():
    print("STDERR:", r.stderr.strip()[:2000])

with open(out_json, "r", encoding="utf-8-sig") as fh:
    got = json.load(fh)
with open(os.path.join(HERE, "proof_records_stage3_b1_v8.json"), "r",
          encoding="utf-8-sig") as fh:
    proofs = json.load(fh)
banked = (proofs.get("doc") or proofs).get("g4_check_rehearsal")

print("\n--- standalone %s ---" % TAG)
for k in sorted(got):
    v = got[k]
    if k == "coverage":
        empty = sorted(rid for rid, cov in (v or {}).items() if not cov)
        print("  coverage: %d rules, %d empty" % (len(v or {}), len(empty)))
        continue
    if isinstance(v, list) and len(v) > 8:
        print("  %s: [%d items] %s..." % (k, len(v), v[:4]))
    else:
        print("  %s: %r" % (k, v))

if TAG != "v4":
    print("\n(standalone reading saved; decomposition handled separately)")
    sys.exit(0)

print("\n--- key-by-key vs banked g4_check_rehearsal ---")
problems = []
banked_keys = set(banked) - {"empty_cov_rules", "note"}
standalone_keys = set(got) - {"coverage"}
only_banked = banked_keys - standalone_keys
only_standalone = standalone_keys - banked_keys
if only_banked:
    problems.append("keys only in banked: %s" % sorted(only_banked))
if only_standalone:
    problems.append("keys only in standalone: %s" % sorted(only_standalone))
for k in sorted(banked_keys & standalone_keys):
    if got[k] != banked[k]:
        problems.append("MISMATCH %s: standalone=%r banked=%r" % (k, got[k], banked[k]))
standalone_empty = sorted(rid for rid, cov in (got.get("coverage") or {}).items()
                          if not cov)
if banked.get("empty_cov_rules") != standalone_empty:
    problems.append("empty_cov_rules differ: banked=%d standalone=%d"
                    % (len(banked.get("empty_cov_rules") or []),
                       len(standalone_empty)))
if "coverage" in banked:
    problems.append("banked record unexpectedly still contains 'coverage'")

if problems:
    print("REPRODUCTION: FAIL")
    for p in problems:
        print(" -", p)
    sys.exit(1)
print("REPRODUCTION: OK -- standalone --check (traces_v4) reproduces the banked")
print("g4_check_rehearsal key-by-key (empty_cov=%s, g4=%s, reason=%s)"
      % (banked.get("empty_cov"), banked.get("g4"), banked.get("reason")))
