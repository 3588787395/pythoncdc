# -*- coding: utf-8 -*-
"""Parent (lead) independent re-verification of the G4 traces_v5 batch.

No builder code is imported; everything is re-derived from raw artifacts.
"""
import hashlib
import json
import os
import sys

R = r"F:\Downloads\pythoncdc-main"
P = lambda *a: os.path.join(R, *a)


def load(p):
    with open(p, "r", encoding="utf-8-sig") as fh:
        return json.load(fh)


def sha16_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def reason_codes(rule_rec):
    out = []
    for x in rule_rec.get("reasons") or []:
        out.append(x["code"] if isinstance(x, dict) else x)
    return out


def main():
    fails = []

    def gate(name, ok, detail=""):
        print("[%s] %s %s" % ("PASS" if ok else "FAIL", name, detail))
        if not ok:
            fails.append(name)

    g4 = P(".trae", "specs", "achieve-any-syntax-completeness", "rounds",
           "round13", "jspace_v3", "fresh", "gate_g4")
    scr = P("test_repros", "stage3_scratch")

    # --- 1. artifact hashes -----------------------------------------------
    t5 = os.path.join(g4, "traces_v5.json")
    inv5 = os.path.join(g4, "trace_inventory_v5.json")
    gate("sha16 traces_v5", sha16_file(t5) == "6e121b4571e61553", sha16_file(t5))
    gate("sha16 inventory_v5", sha16_file(inv5) == "3a11372c775155b9", sha16_file(inv5))

    # --- 2. three-way key-by-key alignment ---------------------------------
    mine_v4 = load(os.path.join(scr, "_g4v5_parent_check_v4.json"))
    mine_v5 = load(os.path.join(scr, "_g4v5_parent_check_v5.json"))
    bld_v4 = load(os.path.join(scr, "_g4v5_check_v4_out.json"))
    bld_v5 = load(os.path.join(scr, "_g4v5_check_v5_out.json"))
    rec8 = load(os.path.join(scr, "proof_records_stage3_b1_v8.json"))
    banked = rec8.get("g4_check_rehearsal") or {}

    def cmp_all(a, b, label, ignore=()):
        keys = set(a) | set(b)
        bad = []
        for k in sorted(keys):
            if k in ignore:
                continue
            if a.get(k) != b.get(k):
                bad.append(k)
        gate(label, not bad, "mismatch_keys=%s" % bad if bad else "all shared keys equal")

    # builder's standalone outs: same check() semantics (note field may differ)
    cmp_all(mine_v4, bld_v4, "parent_v4 == builder_v4", ignore=("note", "empty_cov_rules"))
    cmp_all(mine_v5, bld_v5, "parent_v5 == builder_v5", ignore=("note", "empty_cov_rules"))
    # banked rehearsal: judge in-process preview vs my v4 standalone
    cmp_all(mine_v4, banked, "parent_v4 == banked_rehearsal",
            ignore=("note", "empty_cov_rules", "coverage"))
    # banked empty_cov_rules vs my v4 empty coverage
    my_empty_v4 = sorted(rid for rid, cov in (mine_v4.get("coverage") or {}).items() if not cov)
    gate("banked empty_cov_rules == my v4 empty coverage",
         my_empty_v4 == sorted(banked.get("empty_cov_rules") or []),
         "banked_n=%d mine_n=%d" % (len(banked.get("empty_cov_rules") or []), len(my_empty_v4)))
    # core scalars
    gate("v4 core", (mine_v4["total_rules"], mine_v4["manifest_rules"], mine_v4["empty_cov"],
                     mine_v4["proved"], mine_v4["open"], mine_v4["g4"], mine_v4["reason"])
         == (264, 344, 82, 216, 128, "FAIL", "mapping_or_proof_gap"))
    gate("v5 core", (mine_v5["total_rules"], mine_v5["manifest_rules"], mine_v5["empty_cov"],
                     mine_v5["proved"], mine_v5["open"], mine_v5["g4"], mine_v5["reason"])
         == (264, 344, 43, 216, 128, "FAIL", "mapping_or_proof_gap"))
    # v4 vs v5: only coverage/empty_cov may differ
    cmp_all(mine_v4, mine_v5, "v4 vs v5 differ only in coverage",
            ignore=("coverage", "empty_cov"))

    # --- 3. raw recompute of empty_cov from traces_v5 ----------------------
    uni = load(P(".trae", "specs", "achieve-any-syntax-completeness", "rounds",
                 "round13", "rows", "universe_v6_rebased.json"))
    urids = [r["rule_id"] for r in uni["rules"]]
    gate("universe rule count", len(urids) == 264 and len(set(urids)) == 264,
         "n=%d distinct=%d" % (len(urids), len(set(urids))))

    tv5 = load(t5)
    recs5 = tv5["records"]
    js = load(os.path.join(scr, "judgment_space_stage3_b1_v8.json"))
    jids = {e["id"] for e in js["entries"]}
    gate("traces_v5 record count == 1632", len(recs5) == 1632, "n=%d" % len(recs5))
    gate("traces_v5 entry ids all in v8 jspace",
         all(r["entry_id"] in jids for r in recs5), "")
    gate("traces_v5 entry ids distinct",
         len({r["entry_id"] for r in recs5}) == len(recs5), "")
    gate("every v8 entry traced", {r["entry_id"] for r in recs5} == jids,
         "missing=%d" % len(jids - {r["entry_id"] for r in recs5}))

    covered5 = set()
    for r in recs5:
        covered5 |= set(r.get("rule_ids") or [])
    uncovered5 = sorted(set(urids) - covered5)
    gate("raw empty_cov_v5 == 43", len(uncovered5) == 43, "n=%d" % len(uncovered5))
    gate("raw empty set == check() empty set",
         uncovered5 == sorted(rid for rid, cov in (mine_v5.get("coverage") or {}).items()
                              if not cov), "")
    hit5 = len(set(urids) & covered5)
    gate("rules_hit_true == 221", hit5 == 221, "n=%d" % hit5)

    # --- 4. 43 decomposition vs v8 open reasons ----------------------------
    rules8 = rec8["rules"]
    if isinstance(rules8, dict):
        by_rid = {k: v for k, v in rules8.items()}
    else:
        by_rid = {r["rule_id"]: r for r in rules8}

    def codes(rid):
        return set(reason_codes(by_rid[rid])) if rid in by_rid else set()

    no_occ = sorted(rid for rid in urids if "no_occurrence_in_J" in codes(rid))
    pfas = sorted(rid for rid in urids if "predicate_false_at_site" in codes(rid))
    guard = sorted(rid for rid in urids if "guard_only_symbol_not_observed" in codes(rid))
    neg = sorted(rid for rid in urids if "negative_witness_missing" in codes(rid))
    gate("reason family sizes 40/3/4/1",
         (len(no_occ), len(pfas), len(guard), len(neg)) == (40, 3, 4, 1),
         "no_occ=%d pfas=%d guard=%d neg=%d" % (len(no_occ), len(pfas), len(guard), len(neg)))
    gate("uncovered == no_occ ∪ pfas", uncovered5 == sorted(set(no_occ) | set(pfas)),
         "sym_diff=%s" % sorted(set(uncovered5) ^ (set(no_occ) | set(pfas)))[:8])
    gate("guard+neg all covered", not (set(guard) | set(neg)) & set(uncovered5), "")
    # proved rules all covered
    man = load(os.path.join(scr, "judgment_manifest_v8.json"))
    mstatus = {}
    for r in man["rules"]:
        mstatus[r.get("universe_id") or r.get("rule_id")] = r.get("status")
    proved_uncovered = sorted(rid for rid in urids
                              if mstatus.get(rid) == "proved" and rid not in covered5)
    gate("proved-but-uncovered == 0", not proved_uncovered, "n=%d" % len(proved_uncovered))

    # --- 5. witness spot checks --------------------------------------------
    def entry_rules(entry_id):
        for r in recs5:
            if r["entry_id"] == entry_id:
                return set(r.get("rule_ids") or [])
        return None

    def witness_entry(rid):
        rec = by_rid.get(rid) or {}
        w = rec.get("witnesses") or {}
        pos = w.get("positive") or []
        return pos[0] if pos else None

    spots = [
        ("RULE-9b74da19b3e2", "EXTENDED_ARG", "JS-B1-R4B01"),
        ("RULE-bed4750b6923", "SETUP_ANNOTATIONS", None),
        ("RULE-e4932ccfc508", "_b68_machinery", None),
        ("RULE-d0e49b29cc07", "_TRUE_POLARITY_COND_JUMP_OPS", None),
    ]
    for rid, label, expect_entry in spots:
        we = expect_entry or witness_entry(rid)
        ok = we is not None and rid in (entry_rules(we) or set())
        gate("witness spot %s" % label, ok, "entry=%s" % we)
    # YieldFrom: open, guard_only, but covered via R4B10 guard heat
    yf = "RULE-0453cb2cf048"
    gate("YieldFrom open+covered", mstatus.get(yf) == "open" and yf in covered5
         and "guard_only_symbol_not_observed" in codes(yf), "")
    r10 = entry_rules("JS-B1-R4B10")
    gate("YieldFrom covered by R4B10", r10 is not None and yf in r10, "")
    # CACHE: open neg_missing but guard-true covered
    ca = "RULE-87685c80e83d"
    gate("CACHE open+covered", mstatus.get(ca) == "open" and ca in covered5, "")
    # all 216 proved: positive witness entry rules_true contains the rule
    prov = [rid for rid in urids if mstatus.get(rid) == "proved"]
    gate("proved count 216", len(prov) == 216, "n=%d" % len(prov))
    bad_w = []
    for rid in prov:
        we = witness_entry(rid)
        if we is None or rid not in (entry_rules(we) or set()):
            bad_w.append(rid)
    gate("all proved positive witnesses traced", not bad_w,
         "bad=%s" % bad_w[:6])

    # --- 6. v4 traces: 39 newly covered / 0 newly uncovered -----------------
    tv4 = load(os.path.join(g4, "traces_v4.json"))
    covered4 = set()
    for r in tv4["records"]:
        covered4 |= set(r.get("rule_ids") or [])
    u4 = set(urids) & covered4
    u5 = set(urids) & covered5
    new = sorted(u5 - u4)
    lost = sorted(u4 - u5)
    gate("v4->v5 newly covered == 39", len(new) == 39, "n=%d" % len(new))
    gate("v4->v5 newly uncovered == 0", not lost, "n=%d" % len(lost))
    new_proved = [rid for rid in new if mstatus.get(rid) == "proved"]
    gate("newly covered = 38 proved + YieldFrom",
         len(new_proved) == 38 and sorted(set(new) - set(new_proved)) == [yf],
         "proved=%d open=%s" % (len(new_proved), sorted(set(new) - set(new_proved))))

    print()
    print("PARENT_VERIFY_RESULT: %s (%d fails)" % ("ALL_PASS" if not fails else "FAIL",
                                                   len(fails)))
    if fails:
        print("FAILED GATES: %s" % fails)
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
