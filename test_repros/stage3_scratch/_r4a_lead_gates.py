# -*- coding: utf-8 -*-
"""Lead (parent) gate verification for the R4a v7 chain (pre-commit).

Checks, from the v6/v7 official records only:
  1. hygiene keys at records.runs (parse_errors / run_failures /
     partial_run_failures) for both chains; v7 partial must be exactly the
     3 known legacy_v2 flaky keys (n23_attr_store / m06 / m08)
  2. canaries RULE-2b6f0dcd703d / RULE-e7701666d7b5 / RULE-ed5bec7d7a05:
     proved, fo=0, pyc_runs_with_true monotone (v6 186 -> v7 197)
  3. measurement monotonicity for ALL 264 rules: ev/t/f/fo/reach/with_true
     never decrease v6 -> v7 (pyc corpus is append-only)
  4. witness stability for the v6-proved AND v7-proved intersection:
     enumerate every witnesses/witness_evidence/member_projection
     difference and classify (shift vs improvement); zero silent changes
  5. 26 R4 targets + subscr final v7 status table
  6. artifact hashes (v7 jspace / records / manifest) for the round report
"""
import hashlib
import io
import json
import os

S = r"F:\Downloads\pythoncdc-main\test_repros\stage3_scratch"


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load(path):
    return json.load(io.open(path, encoding="utf-8"))


def rules_index(rec):
    rs = rec.get("rules")
    if isinstance(rs, dict):
        rs = list(rs.values())
    return {r.get("rule_id"): r for r in rs}


v6 = load(os.path.join(S, "proof_records_stage3_b1_v6.json"))
v7 = load(os.path.join(S, "proof_records_stage3_b1_v7.json"))
r6, r7 = rules_index(v6), rules_index(v7)
assert set(r6) == set(r7) and len(r6) == 264

# ---------- 1. hygiene ----------
print("=== hygiene (records.runs) ===")
for tag, rec in (("v6", v6), ("v7", v7)):
    runs = rec.get("runs") or {}
    pe = runs.get("parse_errors") or {}
    rf = runs.get("run_failures") or {}
    pf = runs.get("partial_run_failures") or {}
    print("%s: parse_errors=%d run_failures=%d partial=%d %s" % (
        tag, len(pe), len(rf), len(pf), sorted(pf.keys()) if pf else ""))
    if tag == "v7":
        expected = {"m06", "m08", "n23_attr_store"}
        got = set(pf.keys())
        print("v7 partial == known-3:", got == expected,
              ("extra=%s missing=%s" % (sorted(got - expected),
                                        sorted(expected - got))
               ) if got != expected else "")

# ---------- 2. canaries ----------
print("\n=== canaries (fo must stay 0; with_true monotone) ===")
CANARIES = ("RULE-2b6f0dcd703d", "RULE-e7701666d7b5", "RULE-ed5bec7d7a05")
for rid in CANARIES:
    a, b = r6[rid], r7[rid]
    ma, mb = a.get("measurement") or {}, b.get("measurement") or {}
    print("%s st %s->%s so %s->%s fo %s->%s with_true %s->%s" % (
        rid, a.get("status"), b.get("status"), a.get("symbol_observed"),
        b.get("symbol_observed"), ma.get("pyc_runs_false_only"),
        mb.get("pyc_runs_false_only"), ma.get("pyc_runs_with_true"),
        mb.get("pyc_runs_with_true")))

# ---------- 3. monotonicity over all 264 ----------
print("\n=== monotonicity v6 -> v7 (all 264 rules) ===")
KEYS = ("predicate_evaluations", "true_evaluations", "false_evaluations",
        "pyc_runs_reaching_site", "pyc_runs_with_true", "pyc_runs_false_only")
bad = []
for rid in r6:
    ma = r6[rid].get("measurement") or {}
    mb = r7[rid].get("measurement") or {}
    for k in KEYS:
        if (mb.get(k) or 0) < (ma.get(k) or 0):
            bad.append((rid, k, ma.get(k), mb.get(k)))
print("monotonicity violations:", len(bad), bad[:10])

# ---------- 4. witness stability (proved in both) ----------
print("\n=== witness stability (proved in v6 AND v7) ===")
proved6 = {rid for rid in r6 if r6[rid].get("status") == "proved"}
proved7 = {rid for rid in r7 if r7[rid].get("status") == "proved"}
inter = proved6 & proved7
print("proved v6=%d v7=%d intersection=%d (v7-only=%d)" % (
    len(proved6), len(proved7), len(inter), len(proved7 - proved6)))


def ev_sig(ev):
    if not ev:
        return None
    pos = ev.get("positive") or {}
    neg = ev.get("negative") or {}
    return {
        "pos": {k: pos.get(k) for k in ("file", "line", "bytecode_offset",
                                        "predicate", "observed_value",
                                        "pattern_class", "code_object")},
        "neg": {k: neg.get(k) for k in ("file", "line", "bytecode_offset",
                                        "predicate", "observed_value")},
    }


diffs = []
for rid in sorted(inter):
    a, b = r6[rid], r7[rid]
    wa, wb = a.get("witnesses") or {}, b.get("witnesses") or {}
    if (wa.get("positive") != wb.get("positive")
            or wa.get("negative") != wb.get("negative")):
        diffs.append((rid, "witnesses", wa, wb))
    sa, sb = ev_sig(a.get("witness_evidence")), ev_sig(b.get("witness_evidence"))
    if sa != sb:
        diffs.append((rid, "evidence", sa, sb))
    pa = (a.get("member_projection") or {}).get("symbol_observed")
    pb = (b.get("member_projection") or {}).get("symbol_observed")
    if pa != pb:
        diffs.append((rid, "projection_so", pa, pb))
print("witness/evidence diffs in intersection:", len(diffs))
for d in diffs:
    print("  DIFF %s %s" % (d[0], d[1]))
    print("    v6:", json.dumps(d[2], ensure_ascii=False, default=str)[:420])
    print("    v7:", json.dumps(d[3], ensure_ascii=False, default=str)[:420])

# ---------- 5. 26 targets + subscr final table ----------
print("\n=== 26 R4 targets + subscr: v6 -> v7 ===")
tg = load(os.path.join(S, "_r4_targets.json"))
tlist = (tg.get("predicate_false_at_site", [])
         + tg.get("guard_only_symbol_not_observed", []))
closed = 0
for x in tlist:
    rid = x["rule_id"]
    a, b = r6[rid], r7[rid]
    ma, mb = a.get("measurement") or {}, b.get("measurement") or {}
    mark = ""
    if a.get("status") != "proved" and b.get("status") == "proved":
        closed += 1
        mark = "  <== CLOSED"
    print("%s %-24s %s->%s so %s->%s t %s->%s" % (
        rid, str(x.get("symbol"))[:24], a.get("status"), b.get("status"),
        a.get("symbol_observed"), b.get("symbol_observed"),
        ma.get("true_evaluations"), mb.get("true_evaluations")) + mark)
a, b = r6["RULE-e255ab564575"], r7["RULE-e255ab564575"]
print("RULE-e255ab564575 subscr  %s->%s (exempt registration)%s" % (
    a.get("status"), b.get("status"),
    "  <== CLOSED" if b.get("status") == "proved" else ""))
print("targets closed (strict/exempt among the 26):", closed)

# open reason census v7
c7 = v7.get("counts") or {}
print("\nv7 counts:", json.dumps({
    "total_rules": c7.get("total_rules"), "proved": c7.get("proved"),
    "open": c7.get("open"),
    "open_reasons": c7.get("open_reasons"),
    "proved_strict": c7.get("proved_strict"),
    "structural_negative_exemptions": c7.get("structural_negative_exemptions"),
    "rules_with_source_drift": c7.get("rules_with_source_drift"),
    "distinct_pyc_runs": (v7.get("runs") or {}).get("distinct_pyc_runs"),
}, ensure_ascii=False))

# ---------- 6. artifact hashes ----------
print("\n=== artifact hashes ===")
for name in ("judgment_space_stage3_b1_v7.json",
             "proof_records_stage3_b1_v7.json",
             "judgment_manifest_v7.json"):
    p = os.path.join(S, name)
    full = sha256_file(p)
    print("%-42s sha16=%s sha256=%s size=%d" % (name, full[:16], full,
                                                os.path.getsize(p)))
man = load(os.path.join(S, "judgment_manifest_v7.json"))
print("manifest keys:", sorted(man.keys()))
print("manifest total_rules/universe_sha256:",
      man.get("total_rules"), str(man.get("universe_sha256"))[:16])
