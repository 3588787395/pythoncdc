# -*- coding: utf-8 -*-
"""Query the v6 proof records for the R3N final report: the 8 target rules,
judge run counts, proved/open totals, and artifact sha16s."""
import hashlib
import json
import os
import sys

REPO = r"F:\Downloads\pythoncdc-main"
SCRATCH = os.path.join(REPO, "test_repros", "stage3_scratch")
REC = os.path.join(SCRATCH, "proof_records_stage3_b1_v6.json")
OUT = os.path.join(SCRATCH, "_r3n_v6_report.txt")

TARGETS = [
    ("1", "RULE-4f50e56b6e25", "STORE_FAST"),
    ("2", "RULE-e77fbe9ddbee", "STORE_GLOBAL"),
    ("3", "RULE-840c719d57c6", "STORE_NAME"),
    ("4", "RULE-87685c80e83d", "CACHE"),
    ("5", "RULE-e255ab564575", "subscr"),
    ("6", "RULE-103bb62f62c8", "_frame_heads"),
    ("7", "RULE-ab1d4cc5ec5e", "_STORE_TYPES_R61"),
    ("8", "RULE-572fd2eb12b9", "_STORE_TYPES_R61_chk"),
]


def sha16(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for ch in iter(lambda: fh.read(65536), b""):
            h.update(ch)
    return h.hexdigest()[:16]


def main():
    with open(REC, encoding="utf-8-sig") as fh:
        rec = json.load(fh)
    lines = []
    a = lines.append

    a("=== v6 runs / options ===")
    for k in ("distinct_pyc_runs", "distinct_j_entries", "run_failures",
              "partial_run_failures", "runtime_seconds"):
        a("%s: %r" % (k, rec["runs"].get(k)))
    a("options: %r" % rec.get("options"))
    a("inputs.jspace: %r" % rec["inputs"]["jspace"])
    a("tool: %r %r" % (rec.get("tool"), rec.get("version")))

    rules = rec["rules"]
    proved = [r for r in rules if r["status"] == "proved"]
    open_ = [r for r in rules if r["status"] != "proved"]
    exempt = [r for r in proved
              if "structural_negative_exemption_applied" in r.get("notes", [])]
    strict = [r for r in proved
              if "structural_negative_exemption_applied" not in r.get("notes", [])]
    a("")
    a("=== v6 totals ===")
    a("rules: %d, proved: %d (strict %d + exempt %d), open: %d" % (
        len(rules), len(proved), len(strict), len(exempt), len(open_)))
    a("exempt ids: %s" % sorted(r["rule_id"] for r in exempt))

    a("")
    a("=== 8 target rules ===")
    by_id = {r["rule_id"]: r for r in rules}
    for n, rid, sym in TARGETS:
        r = by_id.get(rid)
        if r is None:
            a("--- rule %s (%s): NOT FOUND" % (n, rid))
            continue
        m = r["measurement"]
        we = r.get("witness_evidence") or {}
        neg = we.get("negative")
        a("--- rule %s %s (%s) ---" % (n, rid, sym))
        a("  status: %s  symbol_observed: %s  guard_only: %s" % (
            r["status"], r["symbol_observed"], r["guard_only"]))
        a("  pattern: %r  anchor: %s" % (r.get("pattern"), r.get("anchor")))
        a("  witnesses: pos=%s neg=%s" % (
            r["witnesses"]["positive"], r["witnesses"]["negative"]))
        if neg:
            a("  neg_evidence: line=%s offset=%s observed=%r result=%s" % (
                neg.get("line"), neg.get("bytecode_offset"),
                neg.get("observed_value"), neg.get("predicate_result")))
        a("  neg_selection: %r" % we.get("negative_selection"))
        a("  weak_neg: %r sel=%r wit=%r" % (
            we.get("weak_negative"), we.get("weak_negative_selection"),
            we.get("weak_negative_witness")))
        a("  measurement: ev=%s t=%s f=%s err=%s reaching=%s with_true=%s "
           "false_only=%s trace_hits=%s anchors=%s/%s" % (
               m["predicate_evaluations"], m["true_evaluations"],
               m["false_evaluations"], m["error_evaluations"],
               m["pyc_runs_reaching_site"], m["pyc_runs_with_true"],
               m["pyc_runs_false_only"], m["trace_hit_entries"],
               m["anchors_located"], m["anchors_declared"]))
        a("  semantic_domain: hosts=%r depths=%r entries=%s" % (
            r["semantic_domain"]["hosts"], r["semantic_domain"]["depths"],
            r["semantic_domain"]["entries"]))
        a("  notes: %r" % r.get("notes"))
        a("  reasons: %r" % [x["code"] for x in r.get("reasons", [])])
        sne = r.get("structural_negative_exemption")
        if sne:
            a("  exemption.verified: %r" % sne.get("verified"))
            a("  exemption.registered.symbol: %r" % sne["registered"]["symbol"])
            a("  exemption.registered.min_true: %r" % (
                sne["registered"]["min_true_evaluations"]))

    a("")
    a("=== artifact sha16s ===")
    for p in ("judgment_space_stage3_b1_v6.json",
              "proof_records_stage3_b1_v6.json",
              "judgment_manifest_v6.json"):
        full = os.path.join(SCRATCH, p)
        a("%s: %s (exists=%s)" % (p, sha16(full), os.path.isfile(full)))

    text = "\n".join(lines) + "\n"
    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    sys.stdout.write(text)
    sys.stdout.write("\n[report written to %s]\n" % OUT)


if __name__ == "__main__":
    main()
