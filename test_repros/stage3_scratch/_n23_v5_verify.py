# -*- coding: utf-8 -*-
"""Parent verification of the stage-3 B1 v5 run (N23 negative-witness batch).

Run: D:/Python/python.exe -X utf8 _n23_v5_verify.py
"""
import json
import os
import sys

REPO = r"F:\Downloads\pythoncdc-main"
SCRATCH = os.path.join(REPO, "test_repros", "stage3_scratch")
V4F = os.path.join(REPO, ".trae", "specs", "achieve-any-syntax-completeness",
                   "rounds", "round13", "rows", "proof_records_stage3_b1_v4_final.json")
V5 = os.path.join(SCRATCH, "proof_records_stage3_b1_v5.json")

NEWLY = ["RULE-08253d92ea26", "RULE-1dd012303932", "RULE-31256e3fd90e",
         "RULE-60c852acef19", "RULE-6997aa6c7097", "RULE-a8dffc095ffd",
         "RULE-b0bb824910b4", "RULE-bfc679b49338", "RULE-db3c378f2dad",
         "RULE-e4ed34fb8c7f", "RULE-e950c889b956"]

EXPECT_OPEN = {
    "RULE-ab1d4cc5ec5e": "R61 #1", "RULE-572fd2eb12b9": "R61 #2",
    "RULE-103bb62f62c8": "_frame_heads [E]", "RULE-5949b5021f68": "#18 STORE_DEREF",
}
EXPECT_OPEN_SYMBOLS = ["STORE_GLOBAL", "STORE_NAME", "STORE_FAST", "CACHE"]

CANARIES = ["RETURN_VALUE", "RESUME", "LOAD_CONST"]


def load(path):
    with open(path, encoding="utf-8-sig") as fh:
        return json.load(fh)


def index(doc):
    rules = doc.get("rules") or doc.get("records") or []
    return {r["rule_id"]: r for r in rules}


def reason1(r):
    for x in (r.get("reasons") or []):
        return x.get("code") if isinstance(x, dict) else x
    return None


def snap(r):
    m = r.get("measurement") or {}
    w = r.get("witnesses") or {}
    return {
        "status": r.get("status"), "symbol": r.get("symbol"),
        "reason": reason1(r), "symbol_observed": r.get("symbol_observed"),
        "ev": m.get("predicate_evaluations"),
        "t": m.get("true_evaluations"), "f": m.get("false_evaluations"),
        "err": m.get("error_evaluations"),
        "runs_reach": m.get("pyc_runs_reaching_site"),
        "runs_true": m.get("pyc_runs_with_true"),
        "runs_false_only": m.get("pyc_runs_false_only"),
        "wn_positive": w.get("positive"), "wn_negative": w.get("negative"),
    }


def main():
    ok = True
    v4, v5 = load(V4F), load(V5)
    old_r, new_r = index(v4), index(v5)
    assert len(old_r) == 264 and len(new_r) == 264, (len(old_r), len(new_r))

    # -- run-level cleanliness --
    print("== run-level ==")
    for k in ("parse_errors", "run_failures", "partial_run_failures"):
        v = v5.get(k)
        print("  %s: %s" % (k, "EMPTY" if not v else json.dumps(v, ensure_ascii=False)))
        if k != "partial_run_failures" and v:
            ok = False
    prf = v5.get("partial_run_failures") or {}
    # K's legacy_v2 crash (mini-1) is hash/order-dependent (flaky defect): the
    # v5 full run did NOT reproduce it, so partial_run_failures may be empty
    # or carry exactly K's entry. Both are acceptable; anything else fails.
    if list(prf) not in ([], ["test_repros/round13_b1/n23_attr_store.pyc"]):
        print("  !! partial_run_failures keys unexpected: %s" % list(prf))
        ok = False
    else:
        if prf:
            print("  K partial entry (flaky crash reproduced): %s" % prf["test_repros/round13_b1/n23_attr_store.pyc"])
        else:
            print("  K flaky legacy_v2 crash NOT reproduced in v5 (defect stays registered)")

    # -- newly proved detail --
    print("\n== newly proved (11) old -> new ==")
    for rid in NEWLY:
        o, n = snap(old_r[rid]), snap(new_r[rid])
        print("  %s %s" % (rid, n["symbol"]))
        print("    old: st=%s so=%s reason=%s ev=%s t=%s f=%s fo=%s" % (
            o["status"], o["symbol_observed"], o["reason"], o["ev"], o["t"],
            o["f"], o["runs_false_only"]))
        print("    new: st=%s so=%s reason=%s ev=%s t=%s f=%s reach=%s true=%s fo=%s" % (
            n["status"], n["symbol_observed"], n["reason"], n["ev"], n["t"],
            n["f"], n["runs_reach"], n["runs_true"], n["runs_false_only"]))
        print("    wn_pos=%s" % (n["wn_positive"],))
        print("    wn_neg=%s" % (n["wn_negative"],))
        if n["status"] != "proved":
            ok = False
    extra = [rid for rid in new_r
             if old_r[rid].get("status") != "proved"
             and new_r[rid].get("status") == "proved"
             and rid not in NEWLY]
    print("  newly-proved outside expectation: %s" % (extra or "none"))
    reg = [rid for rid in new_r if old_r[rid].get("status") == "proved"
           and new_r[rid].get("status") != "proved"]
    print("  regressions: %s" % (reg or "none"))
    if reg:
        ok = False

    # -- reason migration table --
    print("\n== reason migrations (old_reason -> new_reason) for open->open ==")
    mig = {}
    for rid in new_r:
        if old_r[rid].get("status") != "proved" and \
           new_r[rid].get("status") != "proved":
            key = (reason1(old_r[rid]), reason1(new_r[rid]))
            mig[key] = mig.get(key, 0) + 1
    for (a, b), c in sorted(mig.items(), key=lambda x: -x[1]):
        mark = "  <== CHANGED" if a != b else ""
        print("  %-42s -> %-42s %d%s" % (a, b, c, mark))

    # -- expected open set --
    print("\n== expected-open rules ==")
    for rid, label in EXPECT_OPEN.items():
        n = snap(new_r[rid])
        line = "  %s %-18s st=%s so=%s reason=%s ev=%s t=%s f=%s fo=%s" % (
            rid, label, n["status"], n["symbol_observed"], n["reason"],
            n["ev"], n["t"], n["f"], n["runs_false_only"])
        print(line)
        if n["status"] == "proved":
            ok = False
    for sym in EXPECT_OPEN_SYMBOLS:
        hits = [rid for rid in new_r if new_r[rid].get("symbol") == sym]
        for rid in hits:
            n = snap(new_r[rid])
            o = snap(old_r[rid])
            print("  %s %-14s st=%s(old %s) so=%s reason=%s ev=%s t=%s f=%s fo=%s" % (
                rid, sym, n["status"], o["status"], n["symbol_observed"],
                n["reason"], n["ev"], n["t"], n["f"], n["runs_false_only"]))
            if n["status"] == "proved":
                ok = False

    # -- canaries --
    print("\n== canaries ==")
    for sym in CANARIES:
        hits = [rid for rid in new_r if new_r[rid].get("symbol") == sym]
        for rid in hits:
            n = snap(new_r[rid])
            print("  %s %-13s st=%s ev=%s t=%s f=%s reach=%s true=%s fo=%s" % (
                rid, sym, n["status"], n["ev"], n["t"], n["f"],
                n["runs_reach"], n["runs_true"], n["runs_false_only"]))
            if n["runs_false_only"]:
                ok = False

    # -- summary counts --
    s = v5.get("summary") or {}
    print("\n== v5 summary ==")
    print("  " + json.dumps(s, ensure_ascii=False))
    print("\nVERIFY: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
