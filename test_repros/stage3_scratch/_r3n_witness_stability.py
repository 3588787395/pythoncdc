# -*- coding: utf-8 -*-
"""Compare v5 vs v6 witnesses for every rule proved in BOTH rounds: report any
positive/negative witness or selection change (raise-addition flip check)."""
import json
import os

REPO = r"F:\Downloads\pythoncdc-main"
SCRATCH = os.path.join(REPO, "test_repros", "stage3_scratch")
V5 = os.path.join(SCRATCH, "proof_records_stage3_b1_v5.json")
V6 = os.path.join(SCRATCH, "proof_records_stage3_b1_v6.json")
OUT = os.path.join(SCRATCH, "_r3n_witness_stability.txt")


def load(path):
    with open(path, encoding="utf-8-sig") as fh:
        return json.load(fh)


def main():
    old_r = {r["rule_id"]: r for r in load(V5)["rules"]}
    new_r = {r["rule_id"]: r for r in load(V6)["rules"]}
    lines = []
    both_proved = 0
    changes = 0
    for rid in sorted(new_r):
        nr, orr = new_r[rid], old_r.get(rid)
        if orr is None or orr.get("status") != "proved" \
                or nr.get("status") != "proved":
            continue
        both_proved += 1
        ow, nw = orr.get("witnesses") or {}, nr.get("witnesses") or {}
        o_sel = (orr.get("witness_evidence") or {}).get("negative_selection")
        n_sel = (nr.get("witness_evidence") or {}).get("negative_selection")
        if (ow.get("positive"), ow.get("negative"), o_sel) != \
                (nw.get("positive"), nw.get("negative"), n_sel):
            changes += 1
            lines.append("WITNESS CHANGE %s (%s): pos %s -> %s | neg %s -> %s"
                         " | sel %r -> %r" % (
                             rid, nr.get("symbol"), ow.get("positive"),
                             nw.get("positive"), ow.get("negative"),
                             nw.get("negative"), o_sel, n_sel))
    lines.insert(0, "rules proved in both rounds: %d; witness/selection "
                    "changes among them: %d" % (both_proved, changes))
    text = "\n".join(lines) + "\n"
    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    print(text)


if __name__ == "__main__":
    main()
