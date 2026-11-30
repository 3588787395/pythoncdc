"""N23 probe report extractor.

Reads test_repros/stage3_scratch/_n23_probe_records.json and prints, for the
19 neg_missing rules plus the 3 canary rules of the N23 probe:

- status / reasons / notes
- symbol_observed / guard_only / member_projection summary
- witnesses (positive / negative entry ids) + selection kind + structural flag
- measurement: evaluations and pyc_runs_* triple

Also prints the failure-related top-level sections in full and the entry map.

Run: D:/Python/python.exe -X utf8 test_repros/stage3_scratch/_n23_probe_report.py
"""

import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REC = os.path.join(ROOT, "test_repros", "stage3_scratch", "_n23_probe_records.json")
JS = os.path.join(ROOT, "test_repros", "stage3_scratch", "_n23_probe_jspace.json")

# 19 neg_missing rules (+ short label)
TARGETS = [
    ("RULE-e77fbe9ddbee", "STORE_GLOBAL"),
    ("RULE-840c719d57c6", "STORE_NAME"),
    ("RULE-6997aa6c7097", "STORE_SUBSCR"),
    ("RULE-e950c889b956", "_BIND_STORE_OPS"),
    ("RULE-60c852acef19", "_STORE_CHK"),
    ("RULE-1dd012303932", "_STORE_CHK_B56"),
    ("RULE-31256e3fd90e", "_STORE_OPS_R2P02"),
    ("RULE-ab1d4cc5ec5e", "_STORE_TYPES_R61"),
    ("RULE-572fd2eb12b9", "_STORE_TYPES_R61_chk"),
    ("RULE-103bb62f62c8", "_frame_heads"),
    ("RULE-08253d92ea26", "_store_ops"),
    ("RULE-e4ed34fb8c7f", "_store_ops_set"),
    ("RULE-a8dffc095ffd", "attr"),
    ("RULE-b0bb824910b4", "return"),
    ("RULE-bfc679b49338", "_B54_LOADISH_OPS"),
    ("RULE-87685c80e83d", "CACHE"),
    ("RULE-db3c378f2dad", "STORE_ATTR"),
    ("RULE-5949b5021f68", "STORE_DEREF"),
    ("RULE-4f50e56b6e25", "STORE_FAST"),
]

CANARIES = [
    ("RULE-2b6f0dcd703d", "RETURN_VALUE", "agv2:1895"),
    ("RULE-e7701666d7b5", "RESUME", "agv2:2680"),
    ("RULE-ed5bec7d7a05", "LOAD_CONST", "agv2:1080"),
]


def load(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def entry_map(doc):
    """entry id -> (pyc, stem)"""
    m = {}
    for e in doc.get("entries", []):
        eid = e.get("id", "?")
        pyc = e.get("pyc") or e.get("path") or e.get("target") or "?"
        m[eid] = pyc
    return m


def short_pyc(pyc):
    return pyc.replace("test_repros/round13_b1/", "").replace("test_repros\\round13_b1\\", "")


def ids_to_stems(ids, emap):
    out = []
    for i in ids or []:
        p = emap.get(i, "?")
        out.append(f"{i}({short_pyc(p)})")
    return out


def main():
    rec = load(REC)
    js = load(JS)
    emap = entry_map(js)

    rules = rec["rules"]
    by_id = {r["rule_id"]: r for r in rules}

    print("=" * 100)
    print("ENTRY MAP (id -> pyc)")
    for eid in sorted(emap):
        print(f"  {eid} -> {short_pyc(emap[eid])}")

    print("=" * 100)
    print("RUNS / FAILURES")
    runs = rec.get("runs", {})
    for k in sorted(runs):
        v = runs[k]
        if isinstance(v, dict):
            print(f"  {k}: dict with {len(v)} keys")
            for kk, vv in v.items():
                print(f"    {kk}: {vv}")
        elif isinstance(v, list):
            print(f"  {k}: list len={len(v)}")
        else:
            print(f"  {k}: {v}")

    print("=" * 100)
    print("COUNTS (aggregate)")
    counts = rec.get("counts", {})
    for k in sorted(counts):
        v = counts[k]
        if isinstance(v, dict):
            print(f"  {k}: {json.dumps(v, ensure_ascii=False)}")
        else:
            print(f"  {k}: {v}")

    def show(rid, label, extra=""):
        r = by_id.get(rid)
        if r is None:
            print(f"!! rule {rid} NOT FOUND")
            return
        m = r.get("measurement", {})
        mp = r.get("member_projection") or {}
        we = r.get("witness_evidence") or {}
        pos_ev = we.get("positive") or {}
        neg_ev = we.get("negative") or {}
        wneg = we.get("weak_negative") or {}
        b1 = r.get("b1_downgrade")
        reasons = [x.get("code") if isinstance(x, dict) else x for x in (r.get("reasons") or [])]
        print("-" * 100)
        print(f"RULE {rid}  [{label}] {extra}")
        print(f"  symbol={r.get('symbol')!r} scope={r.get('predicate_scope')} status={r.get('status')}")
        print(f"  symbol_observed={r.get('symbol_observed')} guard_only={r.get('guard_only')}")
        print(f"  reasons={reasons}")
        print(f"  notes={r.get('notes')}")
        if b1:
            print(f"  b1_downgrade: b2_status={b1.get('b2_status')} reason={b1.get('reason')}")
        print(f"  witnesses: wp={ids_to_stems(r.get('witnesses', {}).get('positive'), emap)}")
        print(f"              wn={ids_to_stems(r.get('witnesses', {}).get('negative'), emap)}")
        sel = we.get("negative_selection")
        print(f"  negative_selection={sel}  weak_negative_selection={we.get('weak_negative_selection')}"
              f"  weak_negative_witness={we.get('weak_negative_witness')}")
        print(f"  pos evidence: file={pos_ev.get('file')} line={pos_ev.get('line')} "
              f"observed={pos_ev.get('observed_value')} result={pos_ev.get('predicate_result')}"
              f" entry={pos_ev.get('entry') or pos_ev.get('pyc') or pos_ev.get('id')}")
        if neg_ev:
            print(f"  neg evidence: file={neg_ev.get('file')} line={neg_ev.get('line')} "
                  f"observed={neg_ev.get('observed_value')} result={neg_ev.get('predicate_result')}"
                  f" structural_negative={neg_ev.get('structural_negative')}")
        if wneg:
            print(f"  weak neg evidence: file={wneg.get('file')} line={wneg.get('line')} "
                  f"observed={wneg.get('observed_value')} result={wneg.get('predicate_result')}")
        print(f"  member_projection: true={mp.get('true')} false_at_true_guard={mp.get('false_at_true_guard')}"
              f" pyc_runs_with_true={mp.get('pyc_runs_with_true')}"
              f" evals_at_true_guard={mp.get('evaluations_at_true_guard')}"
              f" symbol_observed={mp.get('symbol_observed')}")
        print(f"  measurement: evals={m.get('predicate_evaluations')} true={m.get('true_evaluations')}"
              f" false={m.get('false_evaluations')} errors={m.get('error_evaluations')}"
              f" first_error={m.get('first_error')}")
        print(f"  pyc_runs: reaching_site={m.get('pyc_runs_reaching_site')} with_true={m.get('pyc_runs_with_true')}"
              f" false_only={m.get('pyc_runs_false_only')}")
        sd = r.get("semantic_domain") or {}
        if sd:
            print(f"  semantic_domain: hosts={sd.get('hosts')} depths={sd.get('depths')}"
                  f" entries={sd.get('entries')}")
        comp = r.get("composition_meta") or {}
        if comp:
            print(f"  composition: singleton={comp.get('singleton')} cooccurring={comp.get('cooccurring_rules')}")

    print("=" * 100)
    print("19 TARGET RULES")
    for rid, label in TARGETS:
        show(rid, label)

    print("=" * 100)
    print("3 CANARY RULES (true-bound; any false_only>0 is suspect)")
    for rid, label, anchor in CANARIES:
        show(rid, label, f"(declared anchor {anchor})")

    print("=" * 100)
    print("G4_CHECK_REHEARSAL SUMMARY")
    g = rec.get("g4_check_rehearsal", {})
    for k in sorted(g):
        v = g[k]
        if isinstance(v, list):
            print(f"  {k}: list len={len(v)} first3={v[:3]}")
        elif isinstance(v, dict):
            print(f"  {k}: {json.dumps(v, ensure_ascii=False)[:400]}")
        else:
            print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
