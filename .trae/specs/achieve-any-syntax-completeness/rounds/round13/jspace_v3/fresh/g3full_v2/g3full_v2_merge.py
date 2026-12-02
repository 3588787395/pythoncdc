#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""G3 mutation gate, full rerun V2 -- offline merge + reclassification (r226).

Reads the single checkpoint NDJSON written by ``g3full_v2_run.py``
(one appended compacted line per completed case; the raw per-case record
of this rerun), validates it, and emits the final merged artefacts:

* ``g3full_v2_results.json``   -- JSONL, one line per case in manifest
  order (1180), each with baseline outcome, raw per-mutant rows and the
  reclassified per-mutant rows ``{mid, op, status, reclass, reason}``.
* ``g3full_v2_summary.json``   -- aggregate tables, validation report,
  tool/versions, duration stats, MISSED list, rerun candidates.

No case is ever re-run by this script and no judging is redone here.
The offline reclassification follows the bank four rules verbatim
(G3_FULL_RESULTS.md 2026-11-17, never re-running):

(1) baseline EQUAL + mutant ERROR crash ("product worker/harness error",
    mutant source verifiably compilable)      -> KILLED
(2) baseline EQUAL + mutant INCONCLUSIVE
    ("product execution timed out")           -> KILLED
(3) baseline itself non-EQUAL (DIFFERENT /
    ERROR / INCONCLUSIVE / MIRRORED / load)   -> case-level unjudgeable
(4) mutant source generation failure
    (GENERATION_ERROR)                        -> generator_fixes,
                                                 out of denominator

Anything not covered by the four rules (original-side errors with an
EQUAL baseline, non-timeout inconclusive, mirror anomalies) is reported
verbatim as a residual and listed as a rerun candidate -- never silently
reclassified.  Judge taxonomy (semantic_diff 1.2.0): a product-side load
failure is a LOAD/R0 diff (=> DIFFERENT => KILLED at classify), NOT an
error, so rule (1) crashes are genuine worker/harness crashes only.
"""

from __future__ import annotations

import argparse
import ast
import json
import os
import sys
import time
from datetime import datetime

MERGE_VERSION = "1.0.0"
RAW_KEYS = ["KILLED", "MISSED", "EQUIVALENT", "FALSE_KILL", "INCONCLUSIVE", "ERROR"]


def find_root(start: str) -> str:
    d = start
    for _ in range(12):
        if os.path.isfile(os.path.join(d, "pycdc.py")) and os.path.isdir(os.path.join(d, ".trae")):
            return d
        d = os.path.dirname(d)
    raise SystemExit("repo root not found from " + start)


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = find_root(HERE)

TERMINAL_RUN = {"COMPLETE", "ABORTED_BASELINE", "NO_MUTANTS"}


def load_checkpoint(path: str) -> tuple[dict, dict]:
    """return (last-wins records, validation report)."""
    rep = {"lines_total": 0, "bad_lines": [], "occurrences": {}}
    if not os.path.isfile(path):
        raise SystemExit("checkpoint not found: " + path)
    records = {}
    with open(path, "r", encoding="utf-8") as fh:
        for ln_no, raw in enumerate(fh, 1):
            raw = raw.strip()
            if not raw:
                continue
            rep["lines_total"] += 1
            try:
                rec = json.loads(raw)
                cid = rec.get("case_id")
                if not cid:
                    raise ValueError("line without case_id")
            except (json.JSONDecodeError, ValueError) as exc:
                rep["bad_lines"].append({"line": ln_no, "error": str(exc)[:200]})
                continue
            occ = rep["occurrences"].setdefault(cid, [])
            occ.append(rec.get("run_status"))
            records[cid] = rec  # last wins
    return records, rep


def validate(records: dict, ckpt_rep: dict, manifest: dict) -> dict:
    """lead's point 2: parseable, unique, union==1180, no shard overlap."""
    ids = [c["case_id"] for c in manifest["case_index"]]
    id_set = set(ids)
    v = {
        "lines_total": ckpt_rep["lines_total"],
        "bad_lines": ckpt_rep["bad_lines"],
        "duplicate_case_ids": {},
        "ids_in_checkpoint": len(records),
        "manifest_ids": len(ids),
        "missing_ids": [],
        "unexpected_ids": [],
        "shard_overlap_terminal": [],
        "run_status_gate_violations": [],
    }
    for cid, occ in ckpt_rep["occurrences"].items():
        if len(occ) > 1:
            v["duplicate_case_ids"][cid] = occ
            terminal = [s for s in occ if s in TERMINAL_RUN]
            if len(terminal) > 1:
                v["shard_overlap_terminal"].append({"case_id": cid, "statuses": occ})
    v["missing_ids"] = [i for i in ids if i not in records]
    v["unexpected_ids"] = [i for i in records if i not in id_set]
    for cid, rec in records.items():
        rs = rec.get("run_status")
        b = rec.get("baseline") or {}
        bs = b.get("status")
        if rs == "COMPLETE" and bs != "EQUAL":
            v["run_status_gate_violations"].append(
                {"case_id": cid, "issue": "COMPLETE but baseline %s" % bs})
        if rs == "ABORTED_BASELINE" and bs == "EQUAL":
            v["run_status_gate_violations"].append(
                {"case_id": cid, "issue": "ABORTED_BASELINE but baseline EQUAL"})
        if rs == "NO_MUTANTS" and (rec.get("selected") or 0):
            v["run_status_gate_violations"].append(
                {"case_id": cid, "issue": "NO_MUTANTS but selected>0"})
    v["ok"] = (not v["bad_lines"] and not v["missing_ids"]
               and not v["unexpected_ids"] and not v["shard_overlap_terminal"]
               and not v["run_status_gate_violations"])
    return v


class Reclassifier:
    """rule (1) compile verification without re-judging: regenerate the
    mutant text from the same frozen generator and compile() it."""

    def __init__(self):
        sys.path.insert(0, os.path.join(ROOT, "tools", "completeness"))
        import mutation_test as mt  # frozen tool, read-only
        self.mt = mt
        self._cache = {}  # case_id -> (mid -> mutation) or None

    def _muts(self, case_id: str, product_path: str):
        if case_id in self._cache:
            return self._cache[case_id]
        out = None
        try:
            with open(product_path, "r", encoding="utf-8-sig") as fh:
                src = fh.read()
            tree = ast.parse(src)
            out = {m["mutation_id"]: m
                   for m in self.mt.generate_mutations(tree)}
        except Exception:
            out = None
        self._cache[case_id] = out
        return out

    def compiles(self, case_id: str, product_path: str, mid: str) -> bool | None:
        muts = self._muts(case_id, product_path)
        if not muts or mid not in muts:
            return None
        try:
            with open(product_path, "r", encoding="utf-8-sig") as fh:
                src = fh.read()
            text = self.mt.mutation_source(src, muts[mid])
            compile(text, "<mutant-%s>" % mid, "exec")
            return True
        except Exception:
            return False


def reclass_mutant(row: dict, case_id: str, product_path: str,
                   verifier: Reclassifier) -> tuple[str, str]:
    """return (reclass, reason) for one mutant row of a baseline-EQUAL case."""
    status = row.get("status")
    sem = row.get("semantic_status")
    verdict = row.get("verdict") or {}
    if sem == "GENERATION_ERROR" or (status == "ERROR" and sem is None):
        return "generator_fix", "规则④：变异体源码生成失败（GENERATION_ERROR）"
    if status in ("KILLED", "MISSED", "EQUIVALENT", "FALSE_KILL"):
        if status == "MISSED":
            return "MISSED", ("EQUAL：该变异在 case 的调用下无可观察差异"
                              "（op=%s, desc=%s, 行%s）" %
                              (row.get("op"), row.get("desc"), row.get("lineno")))
        return status, ""
    if status == "ERROR":
        errs = [str(e) for e in (verdict.get("errors") or [])]
        if verdict.get("mirror"):
            return "residual", "MIRRORED_EXCEPTION（基线 EQUAL 下异常，需复跑核证）"
        if any("product worker/harness error" in e for e in errs):
            ok = verifier.compiles(case_id, product_path, row.get("mid"))
            if ok is True:
                return "KILLED", "规则①：崩溃 ERROR（product worker/harness error，变异源码可编译）⇒ KILLED"
            if ok is False:
                return "residual", "崩溃 ERROR 但变异源码复验不可编译（规则①条件不满足，需人工核证）"
            return "residual", "崩溃 ERROR 但无法再生该变异体做编译复验（需人工核证）"
        if any(e.startswith("original") for e in errs):
            return "residual", "original 侧错误（基线 EQUAL 下异常）：" + "; ".join(errs)[:120]
        return "residual", "未归类 ERROR：" + "; ".join(errs)[:120] or "无 errors 记录"
    if status == "INCONCLUSIVE":
        incs = [str(i) for i in (verdict.get("inconclusive") or [])]
        if any("product execution timed out" in i for i in incs):
            return "KILLED", "规则②：product 执行超时 INCONCLUSIVE ⇒ KILLED"
        if incs:
            return "residual", "未归类 INCONCLUSIVE：" + "; ".join(incs)[:120]
        return "residual", "INCONCLUSIVE 无记录原因（需人工核证）"
    return "residual", "未认识的状态 %s/%s" % (status, sem)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--manifest", default=os.path.join(HERE, "g3full_v2_build_manifest.json"))
    ap.add_argument("--checkpoint", default=os.path.join(HERE, "g3full_v2_checkpoint.ndjson"))
    ap.add_argument("--results", default=os.path.join(HERE, "g3full_v2_results.json"))
    ap.add_argument("--summary", default=os.path.join(HERE, "g3full_v2_summary.json"))
    args = ap.parse_args()

    t0 = time.monotonic()
    with open(args.manifest, "r", encoding="utf-8-sig") as fh:
        manifest = json.load(fh)
    records, ckpt_rep = load_checkpoint(args.checkpoint)
    val = validate(records, ckpt_rep, manifest)

    print("[merge] checkpoint lines=%d unique_ids=%d bad=%d missing=%d dup=%d" %
          (val["lines_total"], val["ids_in_checkpoint"], len(val["bad_lines"]),
           len(val["missing_ids"]), len(val["duplicate_case_ids"])), flush=True)
    if val["shard_overlap_terminal"]:
        print("[merge] !! shard overlap (terminal completed twice): %s" %
              json.dumps(val["shard_overlap_terminal"])[:500], flush=True)
    for viol in val["run_status_gate_violations"][:20]:
        print("[merge] !! gate violation: %s" % viol, flush=True)

    verifier = Reclassifier()
    tool_versions = {"mutation_test": verifier.mt.TOOL_VERSION}
    sys.path.insert(0, os.path.join(ROOT, "tools", "completeness"))
    import semantic_diff as sd
    tool_versions["semantic_diff"] = sd.TOOL_VERSION

    _ppath_cache = {}

    def product_path_of(c: dict) -> str:
        """product source abs path, read from the case json (rule-① compile
        verification needs it; case_index deliberately stores no path)."""
        cf = c["case_file"]
        if cf not in _ppath_cache:
            with open(os.path.join(ROOT, cf), "r", encoding="utf-8-sig") as fh:
                _ppath_cache[cf] = json.load(fh)["product"]["source"]
        return _ppath_cache[cf]

    out_lines = []
    totals = {
        "cases_manifest": len(manifest["case_index"]),
        "cases_with_line": 0, "not_run": 0, "run_error": 0,
        "no_mutants": 0, "aborted_baseline": 0,
        "judgeable": 0, "unjudgeable": 0,
    }
    case_outcomes = {}
    baseline_break = {}
    raw = {k: 0 for k in RAW_KEYS}
    raw_error_split = {"crash": 0, "generation": 0, "original_side": 0, "other": 0}
    raw_inconclusive_split = {"product_timeout": 0, "other": 0}
    recls = {"KILLED": 0, "MISSED": 0, "EQUIVALENT": 0, "FALSE_KILL": 0,
             "generator_fix": 0, "residual": 0}
    generator_split = {"identity_no_op": 0, "generation_fail": 0}
    missed_list = []
    residual_list = []
    rerun_candidates = []
    families = {}
    durs = []

    for c in manifest["case_index"]:
        cid = c["case_id"]
        fam = cid.split("-", 2)[1] if cid.count("-") >= 2 else cid
        famrec = families.setdefault(fam, {"cases": 0, "with_line": 0, "judgeable": 0,
                                           "unjudgeable": 0, "KILLED": 0, "MISSED": 0,
                                           "raw_evaluated": 0})
        famrec["cases"] += 1
        line = records.get(cid)
        if line is None:
            totals["not_run"] += 1
            out_lines.append(json.dumps({
                "id": c["entry_id"], "case_id": cid, "run_status": "NOT_RUN",
                "case_outcome": "not_run", "baseline_status": None,
                "unjudgeable_reason": "checkpoint 无该 case 的行",
            }, ensure_ascii=False))
            continue
        totals["cases_with_line"] += 1
        famrec["with_line"] += 1
        rs = line.get("run_status")
        if rs not in case_outcomes:
            case_outcomes[rs] = 0
        case_outcomes[rs] += 1
        if rs == "RUN_ERROR":
            totals["run_error"] += 1
            rerun_candidates.append({"case_id": cid, "why": "RUN_ERROR",
                                     "detail": (line.get("error") or "")[-300:]})
            out_lines.append(json.dumps({
                "id": c["entry_id"], "case_id": cid, "run_status": "RUN_ERROR",
                "case_outcome": "run_error", "baseline_status": None,
                "unjudgeable_reason": "runner 异常（详见 checkpoint 行）",
            }, ensure_ascii=False))
            continue
        b = line.get("baseline") or {}
        bstatus = b.get("status")
        if rs == "NO_MUTANTS":
            totals["no_mutants"] += 1
            out_lines.append(json.dumps({
                "id": c["entry_id"], "case_id": cid, "run_status": "NO_MUTANTS",
                "case_outcome": "no_mutants", "baseline_status": bstatus,
                "generated": line.get("generated"), "selected": 0,
                "identity_skipped": line.get("identity_skipped"),
                "raw_counts": {}, "reclass_counts": {},
                "mutants": [], "identity_fixes": line.get("generator_fixes") or [],
            }, ensure_ascii=False))
            continue
        if rs == "ABORTED_BASELINE":
            totals["aborted_baseline"] += 1
            totals["unjudgeable"] += 1
            famrec["unjudgeable"] += 1
            errs = [str(e) for e in (b.get("errors") or [])]
            incs = [str(i) for i in (b.get("inconclusive") or [])]
            if bstatus == "DIFFERENT":
                reason = "基线 DIFFERENT（ast.unparse 往返即不等，规则③）"
                key = "baseline_DIFFERENT"
            elif bstatus == "MIRRORED_EXCEPTION":
                reason = "基线 MIRRORED_EXCEPTION（规则③）"
                key = "baseline_MIRRORED_EXCEPTION"
            elif bstatus == "INCONCLUSIVE":
                reason = "基线 INCONCLUSIVE：" + "; ".join(incs)[:100] + "（规则③）"
                key = "baseline_INCONCLUSIVE:" + (incs[0] if incs else "?")
            elif bstatus == "ERROR":
                if any("artifact did not load" in e for e in errs):
                    reason = "基线加载/执行失败（original artifact did not load/execute，规则③）"
                    key = "baseline_load_fail"
                else:
                    reason = "基线 ERROR：" + "; ".join(errs)[:100] + "（规则③）"
                    key = "baseline_ERROR:" + (errs[0] if errs else "?")
            else:
                reason = "基线 %s（规则③）" % bstatus
                key = "baseline_%s" % bstatus
            baseline_break[key] = baseline_break.get(key, 0) + 1
            out_lines.append(json.dumps({
                "id": c["entry_id"], "case_id": cid, "run_status": "ABORTED_BASELINE",
                "case_outcome": "unjudgeable", "baseline_status": bstatus,
                "unjudgeable_reason": reason,
                "baseline_dims": b.get("diff_dims"), "baseline_diff_count": b.get("diff_count"),
            }, ensure_ascii=False))
            continue
        # rs == COMPLETE -> judgeable
        totals["judgeable"] += 1
        famrec["judgeable"] += 1
        durs.append(line.get("dur_s") or 0.0)
        generator_split["identity_no_op"] += line.get("identity_skipped") or 0
        rows = []
        case_raw = {k: 0 for k in RAW_KEYS}
        case_recls = dict(recls)
        for k in case_recls:
            case_recls[k] = 0
        for m in (line.get("mutants") or []):
            status = m.get("status")
            sem = m.get("semantic_status")
            if sem == "GENERATION_ERROR" or (status == "ERROR" and sem is None):
                raw_error_split["generation"] += 1
            elif status == "ERROR":
                v = m.get("verdict") or {}
                errs = [str(e) for e in (v.get("errors") or [])]
                if v.get("mirror"):
                    raw_error_split["other"] += 1
                elif any("product worker/harness" in e for e in errs):
                    raw_error_split["crash"] += 1
                elif any(e.startswith("original") for e in errs):
                    raw_error_split["original_side"] += 1
                else:
                    raw_error_split["other"] += 1
            if status in raw:
                raw[status] += 1
                case_raw[status] += 1
            if status == "INCONCLUSIVE":
                v = m.get("verdict") or {}
                incs = [str(i) for i in (v.get("inconclusive") or [])]
                if any("product execution timed out" in i for i in incs):
                    raw_inconclusive_split["product_timeout"] += 1
                else:
                    raw_inconclusive_split["other"] += 1
            famrec["raw_evaluated"] += 1
            r, why = reclass_mutant(m, cid, product_path_of(c), verifier)
            recls[r] = recls.get(r, 0) + 1
            case_recls[r] = case_recls.get(r, 0) + 1
            if r == "generator_fix" and sem != "GENERATION_ERROR":
                generator_split["generation_fail"] += 1
            if r == "MISSED":
                missed_list.append({"case_id": cid, "id": c["entry_id"], "family": fam,
                                    "mid": m.get("mid"), "op": m.get("op"),
                                    "desc": m.get("desc"), "lineno": m.get("lineno"),
                                    "reason": why})
                famrec["MISSED"] += 1
            if r == "residual":
                residual_list.append({"case_id": cid, "id": c["entry_id"],
                                      "mid": m.get("mid"), "op": m.get("op"),
                                      "status": status, "semantic_status": sem,
                                      "reason": why})
                rerun_candidates.append({"case_id": cid, "why": "residual mutant",
                                         "mid": m.get("mid"), "detail": why})
            rows.append({"mid": m.get("mid"), "op": m.get("op"),
                         "status": status, "reclass": r, "reason": why})
        famrec["KILLED"] += case_recls.get("KILLED", 0)
        out_lines.append(json.dumps({
            "id": c["entry_id"], "case_id": cid, "run_status": "COMPLETE",
            "case_outcome": "judgeable", "baseline_status": bstatus,
            "pyc": c["pyc"], "pyc_sha16": line.get("pyc_sha16"),
            "product_sha16": c.get("product_sha16"),
            "generated": line.get("generated"), "selected": line.get("selected"),
            "identity_skipped": line.get("identity_skipped"),
            "dur_s": line.get("dur_s"),
            "raw_counts": case_raw, "reclass_counts": case_recls,
            "mutants": rows,
            "identity_fixes": line.get("generator_fixes") or [],
        }, ensure_ascii=False))

    with open(args.results, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(out_lines) + "\n")

    denom = recls["KILLED"] + recls["MISSED"]
    summary = {
        "merge_version": MERGE_VERSION,
        "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "git_head": manifest.get("git_head"),
        "tool_versions": tool_versions,
        "source_checkpoint": os.path.basename(args.checkpoint),
        "validation": val,
        "case_level": {
            **totals,
            "case_outcomes": case_outcomes,
            "baseline_breakdown_of_unjudgeable": baseline_break,
        },
        "mutant_level_raw": {
            **raw,
            "error_split": raw_error_split,
            "inconclusive_split": raw_inconclusive_split,
            "evaluated": sum(raw.values()),
        },
        "mutant_level_reclassified": {
            **recls,
            "generator_fixes_total": recls["generator_fix"],
            "generator_split": generator_split,
            "mutation_score": (recls["KILLED"] / denom) if denom else None,
            "missed_rate": (recls["MISSED"] / denom) if denom else None,
        },
        "missed_list": missed_list,
        "residual_list": residual_list,
        "rerun_candidates": rerun_candidates,
        "family_aggregates": families,
        "duration_stats": {
            "sum_dur_s": round(sum(durs), 1),
            "mean_dur_s": round(sum(durs) / len(durs), 2) if durs else None,
            "max_dur_s": max(durs) if durs else None,
            "judgeable_cases_timed": len(durs),
        },
    }
    with open(args.summary, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(summary, fh, ensure_ascii=False, indent=1)

    print("[merge] case level: %s" % json.dumps(summary["case_level"], ensure_ascii=False),
          flush=True)
    print("[merge] mutant raw: %s" %
          json.dumps(summary["mutant_level_raw"], ensure_ascii=False), flush=True)
    print("[merge] mutant reclassified: %s" %
          json.dumps(summary["mutant_level_reclassified"], ensure_ascii=False), flush=True)
    print("[merge] MISSED=%d residual=%d rerun_candidates=%d" %
          (len(missed_list), len(residual_list), len(rerun_candidates)), flush=True)
    print("[merge] validation ok=%s bad_lines=%d missing=%d overlap=%d" %
          (val["ok"], len(val["bad_lines"]), len(val["missing_ids"]),
           len(val["shard_overlap_terminal"])), flush=True)
    print("[merge] wrote %s (%d lines) and %s in %.1fs" %
          (os.path.basename(args.results), len(out_lines),
           os.path.basename(args.summary), time.monotonic() - t0), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
