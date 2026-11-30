# -*- coding: utf-8 -*-
"""Query the 8 R3N target rules from the probe-2 records."""
import json
import os

REPO = r"F:\Downloads\pythoncdc-main"
REC = os.path.join(REPO, "test_repros", "stage3_scratch",
                   "_r3n_probe_records.json")
OUT = os.path.join(REPO, "test_repros", "stage3_scratch",
                   "_r3n_probe_report2.txt")

TARGETS = [
    "RULE-4f50e56b6e25",   # 1 STORE_FAST
    "RULE-e77fbe9ddbee",   # 2 STORE_GLOBAL
    "RULE-840c719d57c6",   # 3 STORE_NAME
    "RULE-87685c80e83d",   # 4 CACHE
    "RULE-e255ab564575",   # 5 subscr
    "RULE-103bb62f62c8",   # 6 _frame_heads
    "RULE-ab1d4cc5ec5e",   # 7 _STORE_TYPES_R61
    "RULE-572fd2eb12b9",   # 8 _STORE_TYPES_R61_chk
]


def brief(rec):
    lines = []
    rid = rec.get("rule_id") or rec.get("id")
    lines.append("RULE %s" % rid)
    lines.append("  symbol: %s" % rec.get("symbol"))
    lines.append("  anchor: %s" % rec.get("anchor"))
    lines.append("  verdict: %s" % rec.get("verdict"))
    lines.append("  reason: %s" % rec.get("open_reason"))
    m = rec.get("measurement") or {}
    lines.append("  measurement: ev=%s t=%s f=%s fo=%s" % (
        m.get("predicate_evaluations"),
        m.get("true_evaluations"),
        m.get("false_evaluations"),
        m.get("pyc_runs_false_only")))
    lines.append("  pyc_runs_reaching_site=%s pyc_runs_with_true=%s" % (
        m.get("pyc_runs_reaching_site"), m.get("pyc_runs_with_true")))
    lines.append("  symbol_observed=%s guard_only=%s" % (
        rec.get("symbol_observed"), rec.get("guard_only_symbol")))
    lines.append("  positive=%s" % rec.get("positive_witness_entry"))
    lines.append("  negative=%s" % rec.get("negative_witness_entry"))
    ne = rec.get("negative_evidence") or {}
    if ne:
        lines.append("  neg_evidence: file=%s line=%s value=%r sel=%s" % (
            ne.get("file"), ne.get("line"), ne.get("observed_value"),
            ne.get("selection")))
    pe = rec.get("positive_evidence") or {}
    if pe:
        lines.append("  pos_evidence: file=%s line=%s value=%r" % (
            pe.get("file"), pe.get("line"), pe.get("observed_value")))
    return "\n".join(lines)


def find_records(doc):
    out = {}
    for key in ("rules", "rule_records", "records"):
        seq = doc.get(key)
        if isinstance(seq, list):
            for r in seq:
                rid = r.get("rule_id") or r.get("id")
                if rid in TARGETS:
                    out[rid] = r
            if out:
                return out
    # fallback: top-level dict keyed by rule id
    for rid in TARGETS:
        if rid in doc and isinstance(doc[rid], dict):
            out[rid] = doc[rid]
    return out


def main():
    with open(REC, encoding="utf-8-sig") as fh:
        doc = json.load(fh)
    recs = find_records(doc)
    lines = []
    for rid in TARGETS:
        rec = recs.get(rid)
        if rec is None:
            lines.append("RULE %s  -> NOT FOUND in %s" % (rid, REC))
        else:
            lines.append(brief(rec))
        lines.append("")
    lines.append("top-level keys: %s" % sorted(doc.keys())[:20])
    # summary
    if isinstance(doc.get("summary"), dict):
        lines.append("summary: %s" % json.dumps(
            doc["summary"], ensure_ascii=False)[:2000])
    text = "\n".join(lines)
    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
