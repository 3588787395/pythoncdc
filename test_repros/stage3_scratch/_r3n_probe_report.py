# -*- coding: utf-8 -*-
"""R3N probe report extractor.

Reads test_repros/stage3_scratch/_r3n_probe_records.json and prints, for the
8 R3N target rules plus 4 exemption canaries:

- status / reasons / notes
- symbol_observed / guard_only / member_projection summary
- witnesses (positive / negative entry ids) + selection kind + structural flag
- measurement: evaluations and pyc_runs_* triple

Run: D:/Python/python.exe -X utf8 test_repros/stage3_scratch/_r3n_probe_report.py
"""
import json
import os

REPO = r"F:\Downloads\pythoncdc-main"
REC = os.path.join(REPO, "test_repros", "stage3_scratch",
                   "_r3n_probe_records.json")
JS = os.path.join(REPO, "test_repros", "stage3_scratch",
                  "_r3n_probe_jspace.json")
OUT = os.path.join(REPO, "test_repros", "stage3_scratch",
                   "_r3n_probe_report.txt")

# 8 R3N target rules (+ short label)
TARGETS = [
    ("RULE-4f50e56b6e25", "STORE_FAST", "agv2:938"),
    ("RULE-e77fbe9ddbee", "STORE_GLOBAL", "agv2:938"),
    ("RULE-840c719d57c6", "STORE_NAME", "agv2:938"),
    ("RULE-87685c80e83d", "CACHE", "agv2:2684"),
    ("RULE-e255ab564575", "subscr", "rag:53656"),
    ("RULE-103bb62f62c8", "_frame_heads", "cg:840"),
    ("RULE-ab1d4cc5ec5e", "_STORE_TYPES_R61", "rag:55225"),
    ("RULE-572fd2eb12b9", "_STORE_TYPES_R61_chk", "rag:55601"),
]

CANARIES = [
    ("RULE-2b6f0dcd703d", "RETURN_VALUE", "agv2:1895"),
    ("RULE-e7701666d7b5", "RESUME", "agv2:2680"),
    ("RULE-ed5bec7d7a05", "LOAD_CONST", "agv2:1080"),
    ("RULE-a310f7ea600b", "PREP_RERAISE_STAR", "agv2:23499"),
]


def load(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def entry_map(doc):
    m = {}
    for e in doc.get("entries", []):
        m[e.get("id", "?")] = e.get("pyc") or "?"
    return m


def short_pyc(pyc):
    return str(pyc).replace("test_repros/round13_b1/", "").replace(
        "test_repros\\round13_b1\\", "")


def main():
    rec = load(REC)
    js = load(JS)
    emap = entry_map(js)
    rules = rec["rules"]
    by_id = {r["rule_id"]: r for r in rules}
    out = open(OUT, "w", encoding="utf-8", newline="\n")

    out.write("ENTRY MAP (id -> pyc)\n")
    for eid in sorted(emap):
        out.write("  %s -> %s\n" % (eid, short_pyc(emap[eid])))

    runs = rec.get("runs", {})
    out.write("\nRUNS / FAILURES\n")
    for k in sorted(runs):
        v = runs[k]
        if isinstance(v, dict):
            out.write("  %s:\n" % k)
            for kk in sorted(v):
                out.write("    %s: %s\n" % (kk, v[kk]))
        else:
            out.write("  %s: %s\n" % (k, v))

    def show(rid, label, anchor, extra=""):
        r = by_id.get(rid)
        if r is None:
            out.write("\n%s %s (%s): NOT IN RECORDS\n" % (rid, label, anchor))
            return
        out.write("\n%s %s (%s) %s\n" % (rid, label, anchor, extra))
        out.write("  status=%s reasons=%r\n" % (r.get("status"),
                                                r.get("reasons")))
        out.write("  symbol_observed=%r guard_only=%r member_projection=%r\n"
                  % (r.get("symbol_observed"), r.get("guard_only"),
                     r.get("member_projection")))
        wp = r.get("witnesses", {}).get("positive") or []
        wn = r.get("witnesses", {}).get("negative") or []
        out.write("  positive=%r\n" % (wp,))
        out.write("  negative=%r\n" % (wn,))
        ns = r.get("negative_selection")
        if ns is not None:
            out.write("  negative_selection=%r\n" % (ns,))
        ex = r.get("exemption")
        if ex is not None:
            out.write("  exemption=%r\n" % (ex,))
        m = r.get("measurement", {})
        out.write("  measurement=%r\n" % (m,))
        for note in (r.get("notes") or []):
            out.write("  note: %s\n" % (note,))

    out.write("\n8 R3N TARGET RULES\n")
    for rid, label, anchor in TARGETS:
        show(rid, label, anchor)

    out.write("\n4 CANARY RULES (exemption-registered in 1.2.0)\n")
    for rid, label, anchor in CANARIES:
        show(rid, label, anchor)

    out.write("\nTOP-LEVEL COUNTS\n")
    counts = rec.get("counts", {})
    for k in sorted(counts):
        v = counts[k]
        if isinstance(v, dict):
            out.write("  %s: %s\n" % (k, json.dumps(v, ensure_ascii=False)))
        else:
            out.write("  %s: %s\n" % (k, v))

    out.write("\nRUN HYGIENE\n")
    for k in ("parse_errors", "run_failures", "partial_run_failures"):
        v = rec.get(k)
        if v is None:
            v = rec.get("runs", {}).get(k)
        out.write("  %s=%r\n" % (k, v))
    out.close()
    print("written:", OUT)


if __name__ == "__main__":
    main()
