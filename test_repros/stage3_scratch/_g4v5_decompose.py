#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Decomposition + verification of the traces_v5 reading.

1. stale ids: every traces_v5 entry_id must be a v8 jspace entry (expect 0
   stale); rule ids outside the rebased universe (expect 0 in v5 records).
2. entry coverage rate: how many of the 1632 v8 entries have >=1 rule_true.
3. decomposition of the 43 empty-cov members by v8 status/open reason
   (proof_records_stage3_b1_v8.json): proved_but_uncovered must be 0;
   expect 40 no_occurrence_in_J + 3 predicate_false_at_site.
4. proved-uncovered verification: for ALL 216 proved rules, every positive
   witness entry's v5 record must contain the rule in rules_true. The
   required >=20 sample: 9 R4b new proofs + 7 structural-negative exemptions.
5. v4 -> v5 diff: newly covered / newly uncovered / 29 stale v4 rule ids.
Writes _g4v5_decompose_out.json and prints the tables.
"""
import collections
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(HERE)))
G4 = os.path.join(ROOT, ".trae", "specs",
                  "achieve-any-syntax-completeness", "rounds", "round13",
                  "jspace_v3", "fresh", "gate_g4")
PY = r"D:/Python/python.exe"


def load(p):
    with open(p, "r", encoding="utf-8-sig") as fh:
        return json.load(fh)


traces = load(os.path.join(G4, "traces_v5.json"))
proofs = load(os.path.join(HERE, "proof_records_stage3_b1_v8.json"))
universe = load(os.path.join(ROOT, ".trae", "specs",
                             "achieve-any-syntax-completeness", "rounds",
                             "round13", "rows", "universe_v6_rebased.json"))
jspace = load(os.path.join(HERE, "judgment_space_stage3_b1_v8.json"))
check_v4 = load(os.path.join(HERE, "_g4v5_check_v4_out.json"))
check_v5 = load(os.path.join(HERE, "_g4v5_check_v5_out.json"))

records = traces["records"]
summary = traces["summary"]
prules = {r["rule_id"]: r for r in proofs["rules"]}
universe_ids = [r["rule_id"] for r in universe["rules"]]
universe_set = set(universe_ids)
v8_ids = {e["id"] for e in jspace["entries"]}
rec_by_entry = {r["entry_id"]: r for r in records}

problems = []

# ---- 1. stale ids -------------------------------------------------------- #
stale_entry_ids = sorted(set(rec_by_entry) - v8_ids)
missing_v8_entries = sorted(v8_ids - set(rec_by_entry))
rule_ids_in_v5 = set()
for r in records:
    rule_ids_in_v5.update(r["rules_true"])
    rule_ids_in_v5.update(r["rules_false"])
stale_rule_ids = sorted(rule_ids_in_v5 - universe_set)
if stale_entry_ids:
    problems.append("stale entry ids in traces_v5: %d" % len(stale_entry_ids))
if missing_v8_entries:
    problems.append("v8 entries missing from traces_v5: %d"
                    % len(missing_v8_entries))
if stale_rule_ids:
    problems.append("rule ids in traces_v5 outside rebased universe: %s"
                    % stale_rule_ids[:10])
print("1. stale ids: entry_ids_outside_v8=%d (of %d records); "
      "v8_entries_not_traced=%d; rule_ids_outside_universe=%d"
      % (len(stale_entry_ids), len(records), len(missing_v8_entries),
         len(stale_rule_ids)))

# ---- 2. entry coverage rate ---------------------------------------------- #
entries_with_hit = sum(1 for r in records if r["rules_true"])
entries_no_hit = [r["entry_id"] for r in records if not r["rules_true"]]
print("2. entry coverage: %d/%d entries have >=1 rule_true (%.1f%%); %d without"
      % (entries_with_hit, len(records), 100.0 * entries_with_hit / len(records),
         len(entries_no_hit)))

# ---- 3. decomposition of empty_cov_v5 ------------------------------------ #
covered_true = set()
for r in records:
    covered_true.update(r["rules_true"])
empty_cov_v5 = sorted(rid for rid in universe_ids if rid not in covered_true)
groups = collections.defaultdict(list)
for rid in empty_cov_v5:
    pr = prules.get(rid)
    if pr is None:
        groups["not_in_proof_records"].append(rid)
        continue
    if pr.get("status") == "proved":
        groups["proved_but_uncovered"].append(rid)
    else:
        codes = [c.get("code") for c in (pr.get("reasons") or [])]
        groups[codes[0] if codes else "open_no_reason"].append(rid)
print("3. empty_cov_v5=%d decomposition:" % len(empty_cov_v5))
for k in sorted(groups):
    print("   %-32s %d" % (k, len(groups[k])))
if len(groups.get("proved_but_uncovered", [])):
    problems.append("proved-but-uncovered: %s"
                    % groups["proved_but_uncovered"])
if len(empty_cov_v5) != check_v5.get("empty_cov"):
    problems.append("empty_cov_v5 mismatch: traces=%d check=%d"
                    % (len(empty_cov_v5), check_v5.get("empty_cov")))

# ---- 4. proved-uncovered verification (all 216 proved rules) ------------- #
proved_ids = [rid for rid in universe_ids
              if prules.get(rid, {}).get("status") == "proved"]
r4b_all = sorted(rid for rid in universe_ids
                 if (prules[rid].get("witnesses") or {}).get("positive")
                 and prules[rid]["witnesses"]["positive"][0].startswith("JS-B1-R4B"))
r4b_ids = [rid for rid in r4b_all if prules[rid].get("status") == "proved"]
r4b_open = [rid for rid in r4b_all if prules[rid].get("status") != "proved"]
exempt_ids = sorted(rid for rid in proved_ids
                    if (prules[rid].get("structural_negative_exemption") or {})
                    .get("registered"))
bad_witness = []
for rid in proved_ids:
    pos = (prules[rid].get("witnesses") or {}).get("positive") or []
    if not pos:
        bad_witness.append((rid, "no positive witness"))
        continue
    for eid in pos:
        rec = rec_by_entry.get(eid)
        if rec is None:
            bad_witness.append((rid, "witness entry %s not traced" % eid))
        elif rid not in rec["rules_true"]:
            bad_witness.append((rid, "witness entry %s rules_true lacks rule" % eid))
print("4. proved rules verified against positive witnesses: %d/%d ok"
      % (len(proved_ids) - len({b[0] for b in bad_witness}), len(proved_ids)))
if bad_witness:
    problems.append("proved rules whose positive witness is not covered by v5: "
                    "%d, first: %s" % (len(bad_witness), bad_witness[:5]))
print("   R4B-witnessed rules: %d (%d proved %s; %d open-downgraded %s)"
      % (len(r4b_all), len(r4b_ids), r4b_ids, len(r4b_open), r4b_open))
print("   structural-negative exemptions: %d rules %s" % (len(exempt_ids),
                                                          exempt_ids))
sample = sorted(set(r4b_all) | set(exempt_ids))
if len(sample) < 20:
    extra = [rid for rid in proved_ids if rid not in set(sample)][:20 - len(sample)]
    sample = sorted(set(sample) | set(extra))


def witness_covered(rid):
    for eid in (prules[rid].get("witnesses") or {}).get("positive") or []:
        rec = rec_by_entry.get(eid)
        if rec is None or rid not in rec["rules_true"]:
            return False
    return True


sample_ok = all(witness_covered(rid) for rid in sample
                if (prules[rid].get("witnesses") or {}).get("positive"))
print("   sample verified: %d rules (incl. all 9 R4B + all 7 exemptions): %s"
      % (len(sample), "OK" if sample_ok else "FAIL"))
if not sample_ok:
    problems.append("sample verification failed")

# ---- 5. v4 -> v5 diff ----------------------------------------------------- #
cov_v4 = check_v4.get("coverage") or {}
empty_cov_v4 = [rid for rid in universe_ids if not cov_v4.get(rid)]
empty_v4_set, empty_v5_set = set(empty_cov_v4), set(empty_cov_v5)
newly_covered = sorted(empty_v4_set - empty_v5_set)
newly_uncovered = sorted(empty_v5_set - empty_v4_set)
print("5. v4 -> v5: empty_cov %d -> %d; newly_covered=%d newly_uncovered=%d"
      % (len(empty_v4_set), len(empty_v5_set), len(newly_covered),
         len(newly_uncovered)))
for rid in newly_covered:
    pr = prules.get(rid, {})
    codes = [c.get("code") for c in (pr.get("reasons") or [])]
    print("   + %-22s status=%-7s reason=%s"
          % (rid, pr.get("status"), codes[0] if codes else "-"))
for rid in newly_uncovered:
    pr = prules.get(rid, {})
    print("   - %-22s status=%s" % (rid, pr.get("status")))
if newly_uncovered:
    problems.append("newly uncovered rules: %s" % newly_uncovered)

# v4's 29 stale rule ids (rule ids used by traces_v4 outside the 264-space)
cmp_block = traces.get("comparison_with_traces_v4") or {}
print("   v4 stale rule ids outside rebased universe: %d"
      % len(cmp_block.get("stale_rule_ids_outside_rebased_universe") or []))
print("   shared pycs: %d; run-level rule pairs gained=%d lost=%d changed_pycs=%d"
      % (cmp_block.get("shared_pycs", 0),
         (cmp_block.get("run_rule_pairs_on_shared_pycs") or {}).get("gained_in_v5", 0),
         (cmp_block.get("run_rule_pairs_on_shared_pycs") or {}).get("lost_in_v5", 0),
         (cmp_block.get("run_rule_pairs_on_shared_pycs") or {}).get("changed_pycs", 0)))

out = {
    "traces_v5_summary": summary,
    "stale": {
        "entry_ids_outside_v8": stale_entry_ids,
        "v8_entries_not_traced": missing_v8_entries,
        "rule_ids_outside_universe": stale_rule_ids,
    },
    "entry_coverage": {
        "entries": len(records),
        "with_rule_true": entries_with_hit,
        "rate": round(entries_with_hit / len(records), 4),
        "without_hit": entries_no_hit,
    },
    "empty_cov_v5": {
        "count": len(empty_cov_v5),
        "groups": {k: groups[k] for k in sorted(groups)},
        "members": empty_cov_v5,
    },
    "proved_verification": {
        "proved_rules": len(proved_ids),
        "bad": bad_witness,
        "r4b_witnessed_rules": r4b_all,
        "r4b_proved_rules": r4b_ids,
        "r4b_open_downgraded_rules": r4b_open,
        "exempt_rules": exempt_ids,
        "sample_size": len(sample),
        "sample_ok": sample_ok,
    },
    "v4_to_v5": {
        "empty_cov_v4": len(empty_v4_set),
        "empty_cov_v5": len(empty_v5_set),
        "newly_covered": newly_covered,
        "newly_uncovered": newly_uncovered,
        "stale_rule_ids_v4": cmp_block.get("stale_rule_ids_outside_rebased_universe"),
        "stale_entry_ids_v4": cmp_block.get("stale_entry_ids_not_in_v8_jspace"),
        "v8_entries_never_traced_by_v4": cmp_block.get("v8_entries_never_traced_by_v4"),
        "shared_pycs": cmp_block.get("shared_pycs"),
        "run_rule_pairs_on_shared_pycs": cmp_block.get("run_rule_pairs_on_shared_pycs"),
    },
}
dest = os.path.join(HERE, "_g4v5_decompose_out.json")
with open(dest, "w", encoding="utf-8", newline="\n") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
print("wrote", dest)
if problems:
    print("\nPROBLEMS:")
    for p in problems:
        print(" -", p)
    raise SystemExit(1)
print("\nALL DECOMPOSITION CHECKS PASSED")
