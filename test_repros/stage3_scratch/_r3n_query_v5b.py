# -*- coding: utf-8 -*-
"""Second v5 query: pyc sort order, structural-negative rules, key entries."""
import json
import os
import sys

REPO = r"F:\Downloads\pythoncdc-main"
SCR = os.path.join(REPO, "test_repros", "stage3_scratch")
REC = os.path.join(SCR, "proof_records_stage3_b1_v5.json")
JS = os.path.join(SCR, "judgment_space_stage3_b1_v5.json")


def main():
    out_path = os.path.join(SCR, "_r3n_v5_query2.txt")
    with open(REC, encoding="utf-8-sig") as fh:
        rec = json.load(fh)
    with open(JS, encoding="utf-8-sig") as fh:
        js = json.load(fh)
    entries = js.get("entries", [])
    by_id = {e.get("id"): e for e in entries}

    with open(out_path, "w", encoding="utf-8", newline="\n") as out:
        w = out.write

        w("== proof_records top-level (non-rules) ==\n")
        slim = {k: v for k, v in rec.items() if k not in ("rules",)}
        g4 = slim.get("g4_check_rehearsal")
        if isinstance(g4, dict):
            g4s = {k: v for k, v in g4.items()
                   if not isinstance(v, (list, dict)) or len(json.dumps(v)) < 1500}
            slim["g4_check_rehearsal"] = g4s
            slim["_g4_keys_full"] = sorted(g4.keys())
        w(json.dumps(slim, ensure_ascii=False, indent=1, default=str)[:18000])
        w("\n\n")

        rules = rec.get("rules", [])
        w("== rule status counts ==\n")
        cnt = {}
        for r in rules:
            key = r.get("status")
            if key == "open":
                key = "open:" + ",".join(
                    sorted(x.get("code") if isinstance(x, dict) else str(x)
                           for x in (r.get("reasons") or [])))
            cnt[key] = cnt.get(key, 0) + 1
        for k in sorted(cnt):
            w("  %4d  %s\n" % (cnt[k], k))

        w("\n== open rules with negative_witness_missing ==\n")
        for r in rules:
            if r.get("status") != "proved":
                codes = set(x.get("code") if isinstance(x, dict) else str(x)
                            for x in (r.get("reasons") or []))
                if "negative_witness_missing" in codes:
                    pos = (r.get("witnesses") or {}).get("positive") or []
                    w("  %s %s pos=%s t=%s f=%s fo=%s sym_obs=%s guard_only=%s\n" % (
                        r["rule_id"], r.get("symbol"), pos,
                        (r.get("measurement") or {}).get("true_evaluations"),
                        (r.get("measurement") or {}).get("false_evaluations"),
                        (r.get("measurement") or {}).get("pyc_runs_false_only"),
                        r.get("symbol_observed"), r.get("guard_only")))

        w("\n== structural-negative / exemption applied rules ==\n")
        for r in rules:
            flags = []
            if r.get("structural_negative"):
                flags.append("structural_negative")
            ns = r.get("negative_selection") or {}
            if isinstance(ns, dict) and ns.get("selection") == "same_anchor_diff_pyc":
                flags.append("same_anchor_diff_pyc")
            ex = r.get("structural_negative_exemption")
            if ex:
                flags.append("exemption_applied")
            if flags:
                pos = (r.get("witnesses") or {}).get("positive") or []
                pyc = ""
                if pos and pos[0] in by_id:
                    pyc = by_id[pos[0]].get("pyc")
                w("  %s %s status=%s flags=%s pos=%s raise_pyc=%s\n" % (
                    r["rule_id"], r.get("symbol"), r.get("status"),
                    "+".join(flags), pos, pyc))

        w("\n== ALL proved rules: raise pyc (positive entry's pyc) ==\n")
        raise_pycs = {}
        for r in rules:
            if r.get("status") == "proved":
                pos = (r.get("witnesses") or {}).get("positive") or []
                pyc = by_id[pos[0]].get("pyc") if pos and pos[0] in by_id else "?"
                raise_pycs[r["rule_id"]] = (r.get("symbol"), pyc)
        for rid in sorted(raise_pycs):
            w("  %s %s %s\n" % (rid, raise_pycs[rid][0], raise_pycs[rid][1]))
        w("  total proved: %d\n" % len(raise_pycs))

        w("\n== distinct pyc paths (sorted) ==\n")
        pycs = sorted(set(e.get("pyc") for e in entries))
        for p in pycs:
            n = sum(1 for e in entries if e.get("pyc") == p)
            w("  [%3d entries] %s\n" % (n, p))
        w("  total distinct pycs: %d\n" % len(pycs))

        w("\n== jspace top-level keys ==\n%s\n" % sorted(js.keys()))
        for k in js:
            if k == "entries":
                continue
            v = js[k]
            s = json.dumps(v, ensure_ascii=False, default=str)
            w("-- %s: %s\n" % (k, s[:600]))

        for want in ("JS-ASYNCFOR-001", "JS-B1-N23G", "JS-BOOLOP-055"):
            w("\n== entry %s ==\n" % want)
            e = by_id.get(want)
            w(json.dumps(e, ensure_ascii=False, indent=1, default=str) if e
              else "  NOT FOUND\n")

    print("[ok] wrote %s" % out_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
