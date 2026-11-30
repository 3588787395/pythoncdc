# -*- coding: utf-8 -*-
"""Dump the 8 negative_witness_missing open rules from the v5 proof records."""
import json
import os
import sys

REPO = r"F:\Downloads\pythoncdc-main"
REC = os.path.join(REPO, "test_repros", "stage3_scratch",
                   "proof_records_stage3_b1_v5.json")

TARGET_IDS = [
    "RULE-4f50e56b6e25", "RULE-e77fbe9ddbee", "RULE-840c719d57c6",
    "RULE-87685c80e83d", "RULE-e255ab564575", "RULE-103bb62f62c8",
    "RULE-ab1d4cc5ec5e", "RULE-572fd2eb12b9",
]


def main():
    out_path = os.path.join(REPO, "test_repros", "stage3_scratch",
                            "_r3n_v5_open_dump.txt")
    with open(out_path, "w", encoding="utf-8", newline="\n") as out:
        with open(REC, encoding="utf-8-sig") as fh:
            doc = json.load(fh)
        write = out.write
        write("== top-level keys ==\n")
        write("%s\n" % sorted(doc.keys()))
        for k in ("totals", "summary", "stats", "outcome"):
            if k in doc:
                write("== %s ==\n" % k)
                write(json.dumps(doc[k], ensure_ascii=False, indent=1) + "\n")
        write("== runs ==\n")
        write(json.dumps(doc.get("runs"), ensure_ascii=False, indent=1) + "\n")
        open_rules = []
        for r in doc.get("rules", []):
            codes = [x.get("code") if isinstance(x, dict) else x
                     for x in (r.get("reasons") or [])]
            if r.get("status") != "proved":
                open_rules.append((r["rule_id"], r.get("symbol"), codes))
        write("== all open rules (%d) ==\n" % len(open_rules))
        for rid, sym, codes in open_rules:
            write("  %s %s %s\n" % (rid, sym, codes))
        write("\n")
        for rid in TARGET_IDS:
            match = [r for r in doc.get("rules", []) if r.get("rule_id") == rid]
            if not match:
                write("!! rule %s NOT FOUND in v5 records\n" % rid)
                continue
            r = match[0]
            write("=" * 78 + "\n")
            write(json.dumps(r, ensure_ascii=False, indent=1) + "\n")
    print("[ok] wrote %s" % out_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
