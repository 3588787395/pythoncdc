# -*- coding: utf-8 -*-
"""Dump the N23 probe rule set (19 neg_missing rules + 3 true-bound canaries)
from the round13 universe: rule_id, kind, symbol, pattern, anchor, anchor count.
Read-only helper for the N23 probe report."""
import json
import os

REPO = r"F:\Downloads\pythoncdc-main"
UNIVERSE = os.path.join(
    REPO, ".trae", "specs", "achieve-any-syntax-completeness", "rounds",
    "round13", "rows", "universe_v6_rebased.json")

RULES = [
    # --- 19 neg_missing rules under probe -------------------------------- #
    ("RULE-e77fbe9ddbee", "STORE_GLOBAL", "A/B/C/E"),
    ("RULE-840c719d57c6", "STORE_NAME", "A/B/C/E"),
    ("RULE-6997aa6c7097", "STORE_SUBSCR", "A/B/C/E"),
    ("RULE-e950c889b956", "_BIND_STORE_OPS", "J"),
    ("RULE-60c852acef19", "_STORE_CHK", "C"),
    ("RULE-1dd012303932", "_STORE_CHK_B56", "C"),
    ("RULE-31256e3fd90e", "_STORE_OPS_R2P02", "C"),
    ("RULE-ab1d4cc5ec5e", "_STORE_TYPES_R61", "expected unflippable"),
    ("RULE-572fd2eb12b9", "_STORE_TYPES_R61_chk", "expected unflippable"),
    ("RULE-103bb62f62c8", "_frame_heads", "I"),
    ("RULE-08253d92ea26", "_store_ops", "D/E"),
    ("RULE-e4ed34fb8c7f", "_store_ops_set", "C"),
    ("RULE-a8dffc095ffd", "attr", "G"),
    ("RULE-b0bb824910b4", "return", "F"),
    ("RULE-bfc679b49338", "_B54_LOADISH_OPS", "H"),
    ("RULE-87685c80e83d", "CACHE", "expected unflippable"),
    ("RULE-db3c378f2dad", "STORE_ATTR", "so target K"),
    ("RULE-5949b5021f68", "STORE_DEREF", "so target L"),
    ("RULE-4f50e56b6e25", "STORE_FAST", "so target M"),
    # --- 3 true-bound canaries (crash canaries, ROW4 pattern (ii)) -------- #
    ("RULE-2b6f0dcd703d", "RETURN_VALUE (canary, agv2:1895)", ""),
    ("RULE-e7701666d7b5", "RESUME (canary, agv2:2680)", ""),
    ("RULE-ed5bec7d7a05", "LOAD_CONST (canary, agv2:1080)", ""),
]


def main():
    with open(UNIVERSE, encoding="utf-8-sig") as fh:
        universe = json.load(fh)
    by_id = {r["rule_id"]: r for r in universe.get("rules") or []}
    print("universe total_rules field: %s  actual rules: %d"
          % (universe.get("total_rules"), len(by_id)))
    missing = []
    for rid, label, target in RULES:
        rule = by_id.get(rid)
        if rule is None:
            missing.append(rid)
            print("MISSING %s (%s)" % (rid, label))
            continue
        print("%s | kind=%s | symbol=%s | pattern=%s | anchor=%s | anchors=%d"
              % (rid, rule.get("kind"), rule.get("symbol"), rule.get("pattern"),
                 rule.get("anchor"), len(rule.get("anchors") or [])))
    if missing:
        raise SystemExit("[n23_rule_dump] %d rule ids missing from universe!"
                         % len(missing))
    print("[n23_rule_dump] all %d rule ids present." % len(RULES))


if __name__ == "__main__":
    main()
