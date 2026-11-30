# -*- coding: utf-8 -*-
"""Parent re-verification of the n23r2 (mini-2) deliverables before v5 build.

Spot-checks test_repros/stage3_scratch/_n23r2_records.json against the
subagent report: run-level cleanliness, the 4 false-only target rules, the
2 blocked rules, pyc sha16s of all 21 v5 candidate probe files, and the
entry metadata carried by the two mini J-spaces.
"""
import hashlib
import json
import os

REPO = r"F:\Downloads\pythoncdc-main"
SCRATCH = os.path.join(REPO, "test_repros", "stage3_scratch")
REC = os.path.join(SCRATCH, "_n23r2_records.json")
JS2 = os.path.join(SCRATCH, "_n23r2_jspace.json")
JS1 = os.path.join(SCRATCH, "_n23_probe_jspace.json")

# (stem, expected sha16) -- mini-1 (13) from the checkpoint, n23r2 (8) from
# the subagent report.
SHA = {
    "n23_sf_docstring": "1a5e78cd97678cc1",
    "n23_sf_expr": "eccde00553dc6cee",
    "n23_sf_boolop": "9279e94f8dd5b849",
    "n23_sf_for": "cf89162ce45e2340",
    "n23_bare_with": "5526956e301a73e4",
    "n23_annot_params": "7a74a9e9783cb1ee",
    "n23_subscr_augassign": "d6e20ee6008f9971",
    "n23_b54_selfloop": "6f98d5f86d28351f",
    "n23_genexp": "e0afb7069685e8c8",
    "n23_bind_subscr_slot": "a2c951da1b1c7bb7",
    "n23_attr_store": "68c4264867ec974c",
    "n23_nonlocal": "32a2733045b6abe6",
    "n23_local_store": "4dbdfe81cbf270e3",
    "n23r2_a_subexpr": "542e8354eb7c3e47",
    "n23r2_b56_retval": "fd4d4169fa6324b3",
    "n23r2_c_ternchain": "ec60bb0b8cf483db",
    "n23r2_d_subscr": "b5d1a5913aa37197",
    "n23r2_e_walk": "501b9a0e30c8be30",
    "n23r2_f_selfloop": "e449c7b6497f331f",
    "n23r2_k_attr_wrap": "fcb6d61c96f678c3",
    "n23r2_l_walrus": "b5ac06ca306046a1",
}

TARGETS = {
    "RULE-60c852acef19": "_STORE_CHK",
    "RULE-1dd012303932": "_STORE_CHK_B56",
    "RULE-31256e3fd90e": "_STORE_OPS_R2P02",
    "RULE-bfc679b49338": "_B54_LOADISH_OPS",
    "RULE-e4ed34fb8c7f": "_store_ops_set",
    "RULE-103bb62f62c8": "_frame_heads",
}


def load(p):
    with open(p, encoding="utf-8-sig") as fh:
        return json.load(fh)


def main():
    rec = load(REC)
    rules = {r.get("rule_id"): r
             for r in (rec.get("rules") or rec.get("records") or [])}
    print("== run-level ==")
    for k in ("parse_errors", "run_failures", "partial_run_failures"):
        v = rec.get(k)
        print("  %s: %s" % (k, "EMPTY" if not v
                            else json.dumps(v, ensure_ascii=False)[:500]))
    print("  summary:", json.dumps(rec.get("summary") or {},
                                   ensure_ascii=False)[:600])

    for rid, name in TARGETS.items():
        r = rules.get(rid)
        print("\n== %s (%s) ==" % (name, rid))
        if r is None:
            print("  NOT IN RECORDS")
            continue
        print("  status=%s symbol_observed=%s" % (
            r.get("status"), r.get("symbol_observed")))
        m = r.get("measurement") or {}
        print("  measurement: %s" % json.dumps(m, ensure_ascii=False)[:1000])
        w = r.get("witnesses") or {}
        print("  witnesses: %s" % json.dumps(w, ensure_ascii=False)[:1000])

    print("\n== sha16 verification (21 probe pycs) ==")
    bad = 0
    for stem, want in SHA.items():
        pyc = os.path.join(REPO, "test_repros", "round13_b1",
                           stem + ".pyc")
        py = pyc[:-4] + ".py"
        ok_files = os.path.isfile(pyc) and os.path.isfile(py)
        got = hashlib.sha256(open(pyc, "rb").read()).hexdigest()[:16] \
            if ok_files else "<missing>"
        flag = "OK" if (ok_files and got == want) else "MISMATCH"
        if flag != "OK":
            bad += 1
        print("  %-24s %s want=%s got=%s" % (stem, flag, want, got))
    print("  sha16 mismatches: %d" % bad)

    print("\n== mini-1 entries (JS-B1-N23*) ==")
    j1 = load(JS1)
    for e in j1["entries"]:
        print("  %s %-18s %-18s %s %s" % (
            e.get("id"), e.get("form"), e.get("host"), e.get("depth"),
            e.get("p_j")))
    print("\n== mini-2 entries ==")
    j2 = load(JS2)
    for e in j2["entries"]:
        print("  %s %-18s %-18s %s %s" % (
            e.get("id"), e.get("form"), e.get("host"), e.get("depth"),
            e.get("p_j")))
    print("\nmini-1 count=%d mini-2 count=%d" % (
        len(j1["entries"]), len(j2["entries"])))


if __name__ == "__main__":
    main()
