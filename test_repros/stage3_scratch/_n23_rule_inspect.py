"""Dump one rule record fully from a records JSON (solo or full).

Usage:
  D:/Python/python.exe -X utf8 test_repros/stage3_scratch/_n23_rule_inspect.py <records.json> <RULE-id>
"""

import json
import sys


def main():
    rec_path, rid = sys.argv[1], sys.argv[2]
    with open(rec_path, "r", encoding="utf-8") as f:
        rec = json.load(f)
    for r in rec["rules"]:
        if r["rule_id"] == rid:
            print(json.dumps(r, ensure_ascii=False, indent=1)[:12000])
            return
    print("rule not found:", rid)


if __name__ == "__main__":
    main()
