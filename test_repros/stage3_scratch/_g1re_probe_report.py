# -*- coding: utf-8 -*-
"""G1 recheck r225 (_g1re_probe_report.py): compare fresh probe rerun vs bank probes.

Read-only. Loads:
  bank = fresh/REAL_PACKAGE_AUDIT.json (r76 archived probes)
  new  = test_repros/stage3_scratch/_g1re_audit_rerun_probes.json (r225 fresh probes)
and prints per-pyc status/exit/error_type/first_line equality plus the import chain
(traceback) from the fresh run.
"""
import json
import os
import sys

ROOT = r"F:\Downloads\pythoncdc-main"
FRESH = os.path.join(ROOT, ".trae", "specs", "achieve-any-syntax-completeness",
                     "rounds", "round13", "jspace_v3", "fresh")
SCRATCH = os.path.join(ROOT, "test_repros", "stage3_scratch")


def load(path):
    with open(path, "r", encoding="utf-8-sig") as fh:
        return json.load(fh)


def main():
    bank = load(os.path.join(FRESH, "REAL_PACKAGE_AUDIT.json"))
    new = load(os.path.join(SCRATCH, "_g1re_audit_rerun_probes.json"))
    out = {"per_pyc": [], "summary_bank": bank["summary"],
           "summary_new": new["summary"]}
    same = True
    for pyc in sorted(bank["probes"]):
        b = bank["probes"][pyc]
        n = new["probes"].get(pyc)
        row = {
            "pyc": pyc,
            "bank": {"status": b["status"], "exit_code": b["exit_code"],
                     "error_type": b["error_type"], "first_line": b["first_line"]},
            "new": (None if n is None else
                    {"status": n["status"], "exit_code": n["exit_code"],
                     "error_type": n["error_type"], "first_line": n["first_line"]}),
        }
        keys = ("status", "exit_code", "error_type", "first_line")
        row["verdict_fields_equal"] = (
            n is not None and all(b[k] == n[k] for k in keys))
        row["output_tail_equal"] = (n is not None and b["output_tail"] == n["output_tail"])
        row["command_bank"] = b["command"]
        row["command_new"] = None if n is None else n["command"]
        if not (row["verdict_fields_equal"] and row["output_tail_equal"]):
            same = False
        # import chain from fresh output_tail (traceback lines)
        if n is not None:
            chain = [line for line in n["output_tail"].splitlines()
                     if line.strip().startswith("File \"") or
                     "ModuleNotFoundError" in line or "ImportError" in line or
                     line.startswith(("OK ", "FAIL ", "READ-FAIL "))]
            row["import_chain_fresh"] = chain
        out["per_pyc"].append(row)
    out["all_probe_records_equal_excluding_command"] = same
    out["probes_key_order_bank"] = list(bank["probes"].keys())
    out["probes_key_order_new"] = list(new["probes"].keys())
    out["readings_new_equal_bank"] = new["readings"] == bank["readings"]
    out["conclusion_new_equal_bank"] = new["conclusion"] == bank["conclusion"]
    out["deps_new"] = new["deps"]
    out["packages_new"] = new["packages"]

    out_path = sys.argv[1] if len(sys.argv) > 1 else None
    text = json.dumps(out, ensure_ascii=False, indent=1)
    if out_path:
        with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text + "\n")
        print("[probe-report] wrote %s" % out_path)
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
