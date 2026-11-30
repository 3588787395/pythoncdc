# -*- coding: utf-8 -*-
"""Dump full v5 records for the surprise/sentinel rules + identify the two
no_occurrence_in_J category migrants."""
import json
import os

REPO = r"F:\Downloads\pythoncdc-main"
SCRATCH = os.path.join(REPO, "test_repros", "stage3_scratch")
V4F = os.path.join(REPO, ".trae", "specs", "achieve-any-syntax-completeness",
                   "rounds", "round13", "rows", "proof_records_stage3_b1_v4_final.json")
V5 = os.path.join(SCRATCH, "proof_records_stage3_b1_v5.json")

DUMP_FULL = ["RULE-e4ed34fb8c7f", "RULE-db3c378f2dad",
             "RULE-60c852acef19", "RULE-bfc679b49338"]
NEWLY = ["RULE-08253d92ea26", "RULE-1dd012303932", "RULE-31256e3fd90e",
         "RULE-60c852acef19", "RULE-6997aa6c7097", "RULE-a8dffc095ffd",
         "RULE-b0bb824910b4", "RULE-bfc679b49338", "RULE-db3c378f2dad",
         "RULE-e4ed34fb8c7f", "RULE-e950c889b956"]


def load(path):
    with open(path, encoding="utf-8-sig") as fh:
        return json.load(fh)


def index(doc):
    return {r["rule_id"]: r for r in (doc.get("rules") or doc.get("records"))}


def reason1(r):
    for x in (r.get("reasons") or []):
        return x.get("code") if isinstance(x, dict) else x
    return None


def msnap(r):
    m = r.get("measurement") or {}
    return {k: m.get(k) for k in (
        "predicate_evaluations", "true_evaluations", "false_evaluations",
        "error_evaluations", "pyc_runs_reaching_site", "pyc_runs_with_true",
        "pyc_runs_false_only")}


def main():
    old_r, new_r = index(load(V4F)), index(load(V5))
    out = open(os.path.join(SCRATCH, "_n23_v5_dump.txt"), "w",
               encoding="utf-8", newline="\n")

    def w(s):
        out.write(s + "\n")

    w("== full v5 records ==")
    for rid in DUMP_FULL:
        w("\n---- %s ----" % rid)
        w(json.dumps(new_r[rid], ensure_ascii=False, indent=1))

    w("\n== witnesses of all 11 newly proved (v5) ==")
    for rid in NEWLY:
        r = new_r[rid]
        w("\n-- %s %s" % (rid, r.get("symbol")))
        w(json.dumps(r.get("witnesses"), ensure_ascii=False, indent=1))

    w("\n== no_occurrence_in_J migrants ==")
    for rid in sorted(new_r):
        o, n = old_r[rid], new_r[rid]
        if o.get("status") == "proved" or n.get("status") == "proved":
            continue
        if reason1(o) == "no_occurrence_in_J" and reason1(o) != reason1(n):
            w("\n-- %s %s: %s -> %s" % (
                rid, n.get("symbol"), reason1(o), reason1(n)))
            w("  old msnap: %s" % json.dumps(msnap(o)))
            w("  new msnap: %s" % json.dumps(msnap(n)))
            w("  old so=%s new so=%s" % (
                o.get("symbol_observed"), n.get("symbol_observed")))
    out.close()
    print("wrote _n23_v5_dump.txt")


if __name__ == "__main__":
    main()
