# -*- coding: utf-8 -*-
"""Lead (parent) verification of the r4a-builder mini chain before v7 build.

Dumps, from authoritative artifacts only (mini records / universe / v6 records):
  1. all 26 R4 targets' mini status/so/t/f/fo/reasons/witnesses
  2. UNARY_NEGATIVE vs UNARY_POSITIVE universe rule definitions (resolve the
     identical-measurement anomaly)
  3. STORE_DEREF / LOAD_CLASSDEREF witness evidence (verify promoted-root
     mechanism from judge-side evidence, not the broken standalone trace)
  4. subscr in mini + v6 positive-witness detail (verify exemption inputs:
     JS-B1-N23G, bytecode_offset 640)
  5. mini1 jspace entry list (root-promotion disclosure check)
  6. build report (determinism / rebuild-twice stability)
"""
import json, io, os

S = r"F:\Downloads\pythoncdc-main\test_repros\stage3_scratch"
U = (r"F:\Downloads\pythoncdc-main\.trae\specs\achieve-any-syntax-completeness"
     r"\rounds\round13\rows\universe_v6_rebased.json")


def load_rules(path):
    d = json.load(io.open(path, encoding="utf-8"))
    rules = d.get("rules")
    if isinstance(rules, dict):
        rules = list(rules.values())
    elif not isinstance(rules, list):
        rules = []
    return d, {r.get("rule_id"): r for r in rules}


# ---------- 1. mini records: all 26 targets ----------
md, midx = load_rules(os.path.join(S, "_r4a_mini1_records.json"))
print("mini rules:", len(midx), "| entries:", (md.get("runs") or {}).get("distinct_pyc_runs"))
c = md.get("counts") or {}
print("mini counts.proved:", c.get("proved"), "open:", c.get("open"),
      "| structural_negative_exemptions:", c.get("structural_negative_exemptions"))
runs = md.get("runs") or {}
print("hygiene: parse_errors=%d run_failures=%d partial=%d" % (
    len(runs.get("parse_errors") or {}), len(runs.get("run_failures") or {}),
    len(runs.get("partial_run_failures") or {})))

tg = json.load(io.open(os.path.join(S, "_r4_targets.json"), encoding="utf-8"))
tlist = tg.get("predicate_false_at_site", []) + tg.get("guard_only_symbol_not_observed", [])
print("\n=== 26 targets in mini ===")
for x in tlist:
    rid = x["rule_id"]
    r = midx.get(rid, {})
    m = r.get("measurement") or {}
    w = r.get("witnesses") or {}
    codes = [rr.get("code") for rr in (r.get("reasons") or [])]
    print("%s %-22s st=%-7s so=%-5s ev=%s t=%s f=%s fo=%s | pos=%s neg=%s | %s" % (
        rid, str(x.get("symbol", ""))[:22], r.get("status", "?"),
        r.get("symbol_observed", "?"), m.get("evaluations"), m.get("true_evaluations"),
        m.get("false_evaluations"), m.get("pyc_runs_false_only"),
        w.get("positive"), w.get("negative"), codes))

# ---------- 2/3. evidence for the 4 key rules ----------
print("\n=== witness_evidence: UNARY_NEG / UNARY_POS / STORE_DEREF / LOAD_CLASSDEREF ===")
for rid in ("RULE-da070a431a90", "RULE-b85ddfe6b1a8",
            "RULE-5949b5021f68", "RULE-b620fe7fb512"):
    r = midx.get(rid, {})
    ev = r.get("witness_evidence") or {}
    print("\n--- %s (%s) st=%s so=%s" % (rid, (r.get("pattern") or {}).get("symbol") if isinstance(r.get("pattern"), dict) else "?", r.get("status"), r.get("symbol_observed")))
    print("  evidence keys:", sorted(ev.keys()))
    print("  positive:", json.dumps(ev.get("positive"), ensure_ascii=False, default=str)[:700])
    negs = ev.get("negatives") or ev.get("negative") or []
    print("  negative:", json.dumps(negs, ensure_ascii=False, default=str)[:400])
    mp = r.get("member_projection") or {}
    print("  member_projection:", json.dumps(mp, ensure_ascii=False, default=str)[:400])

# ---------- 4. subscr in mini + v6 ----------
r = midx.get("RULE-e255ab564575", {})
m = r.get("measurement") or {}
print("\n=== subscr in mini ===  st=%s so=%s ev=%s t=%s" % (
    r.get("status"), r.get("symbol_observed"), m.get("evaluations"), m.get("true_evaluations")))

_, vidx = load_rules(os.path.join(S, "proof_records_stage3_b1_v6.json"))
r = vidx.get("RULE-e255ab564575", {})
ev = r.get("witness_evidence") or {}
print("=== subscr in v6 ===  st=%s so=%s" % (r.get("status"), r.get("symbol_observed")))
print("  witnesses:", json.dumps(r.get("witnesses"), ensure_ascii=False, default=str)[:300])
print("  positive evidence:", json.dumps(ev.get("positive"), ensure_ascii=False, default=str)[:700])

# ---------- 5. universe: the two unary rules ----------
ud = json.load(io.open(U, encoding="utf-8"))
ur = ud.get("rules")
if isinstance(ur, dict):
    ur = list(ur.values())
uidx = {r.get("rule_id"): r for r in (ur or [])}
print("\n=== universe rules:", len(uidx))
for rid in ("RULE-da070a431a90", "RULE-b85ddfe6b1a8"):
    r = uidx.get(rid, {})
    print("\n--- universe %s ---" % rid)
    print(json.dumps(r, ensure_ascii=False, default=str)[:3000])

# ---------- 6. mini jspace entries + build report ----------
mj = json.load(io.open(os.path.join(S, "_r4a_mini1_jspace.json"), encoding="utf-8"))
ents = mj.get("entries") or []
print("\n=== mini1 jspace entries:", len(ents))
for e in ents:
    im = e.get("input_model") or {}
    note = im.get("note") or e.get("note") or ""
    print("  %-14s pyc=%-34s label=%-12s %s" % (
        e.get("id"), str(e.get("pyc") or e.get("pyc_path"))[:34],
        str(e.get("expected_label"))[:12], str(note)[:90]))

br = json.load(io.open(os.path.join(S, "_r4a_build_report.json"), encoding="utf-8"))
print("\n=== build report ===")
print(json.dumps(br, ensure_ascii=False, default=str)[:3500])
