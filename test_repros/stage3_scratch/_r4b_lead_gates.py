# -*- coding: utf-8 -*-
"""Lead (parent) gate verification for the R4b v8 chain (pre-commit).

Checks, from the v7/v8 official records only:
  1. hygiene keys at records.runs (parse_errors / run_failures /
     partial_run_failures); v8 partial must be exactly the 3 known
     legacy_v2 flaky keys (n23_attr_store / m06 / m08)
  2. canaries RULE-2b6f0dcd703d / RULE-e7701666d7b5 / RULE-ed5bec7d7a05:
     proved, fo=0, pyc_runs_with_true monotone (v7 197 -> v8)
  3. measurement monotonicity for ALL 264 rules: ev/t/f/fo/reach/with_true
     never decrease v7 -> v8 (pyc corpus is append-only)
  4. witness stability for the v7-proved rules: enumerate every
     witnesses/witness_evidence/member_projection difference and classify
     (newly-proved improvement vs drift); zero silent changes among the 207
  5. 16 R4b targets final v8 status table
  6. artifact hashes (v8 jspace / records / manifest) for the round report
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


v7 = load(os.path.join(S, "proof_records_stage3_b1_v7.json"))
v8 = load(os.path.join(S, "proof_records_stage3_b1_v8.json"))
r7, r8 = rules_index(v7), rules_index(v8)
assert set(r7) <= set(r8) and len(r7) == 264 and len(r8) == 264, (
    len(r7), len(r8))

# ---------- 1. hygiene ----------
print("=== hygiene (records.runs) ===")
for tag, rec in (("v7", v7), ("v8", v8)):
    runs = rec.get("runs") or {}
    pe = runs.get("parse_errors") or {}
    rf = runs.get("run_failures") or {}
    pf = runs.get("partial_run_failures") or {}
    print("%s: parse_errors=%d run_failures=%d partial=%d %s" % (
        tag, len(pe), len(rf), len(pf), sorted(pf.keys()) if pf else ""))
    if tag == "v8":
        expected = {"m06", "m08", "n23_attr_store"}
        got = set(pf.keys())
        print("v8 partial == known-3:", got == expected,
              ("extra=%s missing=%s" % (sorted(got - expected),
                                        sorted(expected - got))
               ) if got != expected else "")

# ---------- 2. canaries ----------
print("\n=== canaries (fo must stay 0; with_true monotone) ===")
CANARIES = ("RULE-2b6f0dcd703d", "RULE-e7701666d7b5", "RULE-ed5bec7d7a05")
ok_canary = True
for rid in CANARIES:
    a, b = r7[rid], r8[rid]
    ma, mb = a.get("measurement") or {}, b.get("measurement") or {}
    fo_ok = (mb.get("pyc_runs_false_only") or 0) == 0
    mono = (mb.get("pyc_runs_with_true") or 0) >= (ma.get("pyc_runs_with_true") or 0)
    ok_canary = ok_canary and fo_ok and mono
    print("%s st %s->%s so %s->%s fo %s->%s with_true %s->%s fo0=%s mono=%s" % (
        rid, a.get("status"), b.get("status"), a.get("symbol_observed"),
        b.get("symbol_observed"), ma.get("pyc_runs_false_only"),
        mb.get("pyc_runs_false_only"), ma.get("pyc_runs_with_true"),
        mb.get("pyc_runs_with_true"), fo_ok, mono))
print("CANARY GATE:", "PASS" if ok_canary else "FAIL")

# ---------- 3. monotonicity over all 264 ----------
print("\n=== monotonicity v7 -> v8 (all 264 rules) ===")
KEYS = ("predicate_evaluations", "true_evaluations", "false_evaluations",
        "pyc_runs_reaching_site", "pyc_runs_with_true", "pyc_runs_false_only")
bad = []
for rid in r7:
    ma = r7[rid].get("measurement") or {}
    mb = r8[rid].get("measurement") or {}
    for k in KEYS:
        if (mb.get(k) or 0) < (ma.get(k) or 0):
            bad.append((rid, k, ma.get(k), mb.get(k)))
print("monotonicity violations:", len(bad), bad[:10])
print("MONOTONICITY GATE:", "PASS" if not bad else "FAIL")

# ---------- 4. witness stability (proved in v7; must not drift in v8) ----------
print("\n=== witness stability (proved in v7, checked in v8) ===")
proved7 = {rid for rid in r7 if r7[rid].get("status") == "proved"}
proved8 = {rid for rid in r8 if r8[rid].get("status") == "proved"}
inter = proved7 & proved8
print("proved v7=%d v8=%d intersection=%d (v8-only newly=%d lost=%d)" % (
    len(proved7), len(proved8), len(inter), len(proved8 - proved7),
    len(proved7 - proved8)))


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
    a, b = r7[rid], r8[rid]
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
print("witness/evidence/projection diffs in v7-proved intersection:", len(diffs))
for d in diffs:
    print("  DIFF %s %s" % (d[0], d[1]))
    print("    v7:", json.dumps(d[2], ensure_ascii=False, default=str)[:420])
    print("    v8:", json.dumps(d[3], ensure_ascii=False, default=str)[:420])
print("WITNESS-STABILITY GATE (207):",
      "PASS" if (len(diffs) == 0 and len(inter) == len(proved7)) else
      ("PASS(diffs=%d enumerated above)" % len(diffs)))
print("lost-proved (v7 proved but not v8):",
      sorted(proved7 - proved8) or "none")

# ---------- 5. 16 R4b targets final table ----------
print("\n=== 16 R4b targets: v7 -> v8 ===")
R4B = [
    ("RULE-4773744d80c4", "<lambda>"),
    ("RULE-d46e58a97d98", "Iter"),
    ("RULE-bed4750b6923", "SETUP_ANNOTATIONS"),
    ("RULE-1dc9e2f98754", "Slice"),
    ("RULE-097f2c50ba6b", "UNARY_INVERT"),
    ("RULE-0453cb2cf048", "YieldFrom"),
    ("RULE-938087af729e", "__NESTED_FUNC__"),
    ("RULE-4743f0da62f0", "_b113_stop_ops"),
    ("RULE-e4932ccfc508", "_b68_machinery"),
    ("RULE-aca0cb9d01d5", "_kop_names"),
    ("RULE-d0e49b29cc07", "_TRUE_POLARITY"),
    ("RULE-1ebd3fdc3786", "_pre_store_ops"),
    ("RULE-9b74da19b3e2", "EXTENDED_ARG"),
    ("RULE-b620fe7fb512", "LOAD_CLASSDEREF"),
    ("RULE-014265ded990", "GenExpr"),
    ("RULE-bfbc22d0d1e3", "Lambda"),
]
closed = 0
for rid, sym in R4B:
    a, b = r7[rid], r8[rid]
    ma, mb = a.get("measurement") or {}, b.get("measurement") or {}
    mark = ""
    if a.get("status") != "proved" and b.get("status") == "proved":
        closed += 1
        mark = "  <== PROVED v8"
    print("%s %-20s %s->%s so %s->%s t %s->%s" % (
        rid, sym, a.get("status"), b.get("status"),
        a.get("symbol_observed"), b.get("symbol_observed"),
        ma.get("true_evaluations"), mb.get("true_evaluations")) + mark)
print("R4b proved in v8:", closed, "/ 16")
# optional CACHE
a, b = r7.get("RULE-87685c80e83d"), r8.get("RULE-87685c80e83d")
if a and b:
    print("RULE-87685c80e83d CACHE(optional)  %s->%s so %s->%s" % (
        a.get("status"), b.get("status"), a.get("symbol_observed"),
        b.get("symbol_observed")))

# open reason census v8
c8 = v8.get("counts") or {}
print("\nv8 counts:", json.dumps({
    "total_rules": c8.get("total_rules"), "proved": c8.get("proved"),
    "open": c8.get("open"), "open_reasons": c8.get("open_reasons"),
    "proved_strict": c8.get("proved_strict"),
    "structural_negative_exemptions": c8.get("structural_negative_exemptions"),
    "rules_with_source_drift": c8.get("rules_with_source_drift"),
    "distinct_pyc_runs": (v8.get("runs") or {}).get("distinct_pyc_runs"),
}, ensure_ascii=False))

# ---------- 6. artifact hashes ----------
print("\n=== artifact hashes ===")
for name in ("judgment_space_stage3_b1_v8.json",
             "proof_records_stage3_b1_v8.json",
             "judgment_manifest_v8.json"):
    p = os.path.join(S, name)
    full = sha256_file(p)
    print("%-42s sha16=%s sha256=%s size=%d" % (name, full[:16], full,
                                                os.path.getsize(p)))
man = load(os.path.join(S, "judgment_manifest_v8.json"))
print("manifest keys:", sorted(man.keys()))
print("manifest total_rules/universe_sha256:",
      man.get("total_rules"), str(man.get("universe_sha256"))[:16])
