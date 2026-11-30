# -*- coding: utf-8 -*-
"""Scan the R3N probe records: rules grouped by anchor file, split by whether
they produced any predicate evaluation.  Shows whether the region pipeline
(region_ast_generator.py / comprehension_generator.py / region_analyzer.py)
produced any evaluation at all in the probe run.

Run: D:/Python/python.exe -X utf8 test_repros/stage3_scratch/_r3n_probe_anchor_scan.py
"""
import json
import os
from collections import Counter

REPO = r"F:\Downloads\pythoncdc-main"
REC = os.path.join(REPO, "test_repros", "stage3_scratch",
                   "_r3n_probe_records.json")


def main():
    with open(REC, encoding="utf-8") as fh:
        rec = json.load(fh)
    nonzero = Counter()
    zero = Counter()
    examples = {}
    for r in rec["rules"]:
        anchor = str(r.get("anchor") or "")
        f = anchor.split(":")[0] if ":" in anchor else anchor
        ev = (r.get("measurement") or {}).get("predicate_evaluations") or 0
        (nonzero if ev else zero)[f] += 1
        if ev:
            examples.setdefault(f, []).append(
                (r.get("rule_id"), anchor, ev))
    print("rules with ev>0 by anchor file:")
    for f, n in sorted(nonzero.items()):
        print("  %-58s %d" % (f, n))
        for rid, anchor, ev in examples[f][:4]:
            print("      e.g. %s %s ev=%d" % (rid, anchor, ev))
    print("rules with ev=0 by anchor file:")
    for f, n in sorted(zero.items()):
        print("  %-58s %d" % (f, n))


if __name__ == "__main__":
    main()
