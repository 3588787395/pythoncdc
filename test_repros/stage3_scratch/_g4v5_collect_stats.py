#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Collect traces_v5.json / trace_inventory_v5.json stats + summary numbers
for G4_V5_READINGS.md and the final notes."""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(HERE)))
G4 = os.path.join(ROOT, ".trae", "specs",
                  "achieve-any-syntax-completeness", "rounds", "round13",
                  "jspace_v3", "fresh", "gate_g4")


def sha16(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


t5 = os.path.join(G4, "traces_v5.json")
inv = os.path.join(G4, "trace_inventory_v5.json")
ckpt = os.path.join(G4, "traces_v5_checkpoint.jsonl")
with open(t5, "r", encoding="utf-8") as fh:
    d = json.load(fh)
s = d["summary"]
print("traces_v5.json: %.1f MB, sha16=%s" % (os.path.getsize(t5) / 1e6, sha16(t5)))
print("trace_inventory_v5.json: %.1f MB, sha16=%s"
      % (os.path.getsize(inv) / 1e6, sha16(inv)))
print("checkpoint: %.1f MB" % (os.path.getsize(ckpt) / 1e6))
print("inputs:", json.dumps(d["inputs"], indent=1))
print("summary:")
for k in ("distinct_pyc_runs", "distinct_pyc", "entries", "run_failures",
          "partial_run_failures", "partial_run_failures_detail",
          "rules_total", "rules_hit_true", "rules_false_at_site",
          "rules_hit_true_and_false", "empty_cov_true",
          "empty_cov_true_with_located_predicate",
          "rules_predicate_not_located", "rules_predicate_never_evaluated",
          "predicate_evaluations", "predicate_evaluations_true",
          "predicate_evaluations_false", "predicate_evaluation_errors",
          "run_rule_pairs_true", "run_rule_pairs_false",
          "candidates_located", "declared_anchors", "anchor_files",
          "parse_errors", "unmapped_source_predicates",
          "run_failures_detail", "pipelines", "resume",
          "runtime_seconds_pipeline", "elapsed_seconds_this_process"):
    print("  %s: %s" % (k, json.dumps(s.get(k), ensure_ascii=False)))
c = d.get("comparison_with_traces_v4") or {}
print("comparison keys:", {k: c[k] for k in (
    "traces_v4_records", "traces_v4_entries", "traces_v4_distinct_pycs",
    "traces_v4_rule_id_pairs_per_entry", "traces_v4_summary_echo",
    "universe_rules", "v4_rules_hit_within_rebased_universe",
    "v5_rules_hit_true", "rules_hit_delta", "empty_cov_v4_effective",
    "empty_cov_v5", "stale_rule_ids_outside_rebased_universe",
    "stale_entry_ids_not_in_v8_jspace", "v8_entries_never_traced_by_v4",
    "shared_pycs", "run_rule_pairs_on_shared_pycs")})
