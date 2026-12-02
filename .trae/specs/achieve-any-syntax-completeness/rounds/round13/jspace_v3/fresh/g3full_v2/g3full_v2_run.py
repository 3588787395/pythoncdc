#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""G3 mutation gate, full rerun V2 -- resumable runner (r226, 2026-12-02).

Replaces the lost ``D:/temp/opencode/cl_layout/g3full/g3full_run.py``
tooling of the 2026-11-17 bank run.  Reads the case jsons produced by
``g3full_v2_build.py`` (order taken from the build manifest, which
follows the b275 judgment-space entry order) and runs, in-process,

    tools/completeness/mutation_test.run_mutations(case, product_source,
                                                   max_mutants=25)

for every case, appending ONE compacted checkpoint line per completed
case to a single NDJSON checkpoint (the raw, committed per-case result
record of this rerun).

Resume rule: a case whose LAST checkpoint line has run_status in
{COMPLETE, ABORTED_BASELINE, NO_MUTANTS} is skipped as done; RUN_ERROR
lines are retried.  The checkpoint is append-only; the merge step
(``g3full_v2_merge.py``) resolves last-wins per case_id.

Mutants that mutate (pun intended) nothing are not re-run; all judging
is performed by the frozen tools, this script only compacts results.
``tools/`` and ``core/`` are never modified.

Usage:
    D:/Python/python.exe -X utf8 g3full_v2_run.py            # full run
    D:/Python/python.exe -X utf8 g3full_v2_run.py --limit 10 # smoke
    D:/Python/python.exe -X utf8 g3full_v2_run.py \
        --only G3V2-JS-IF-001,G3V2-JS-TRY-009 --checkpoint <file>
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import traceback
from datetime import datetime

TERMINAL = {"COMPLETE", "ABORTED_BASELINE", "NO_MUTANTS"}


def find_root(start: str) -> str:
    d = start
    for _ in range(12):
        if os.path.isfile(os.path.join(d, "pycdc.py")) and os.path.isdir(os.path.join(d, ".trae")):
            return d
        d = os.path.dirname(d)
    raise SystemExit("repo root not found from " + start)


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = find_root(HERE)
sys.path.insert(0, os.path.join(ROOT, "tools", "completeness"))

import mutation_test as mt   # noqa: E402  (frozen tool, read-only)
import semantic_diff as sd   # noqa: E402  (frozen tool, read-only)

DEFAULT_MANIFEST = os.path.join(HERE, "g3full_v2_build_manifest.json")
DEFAULT_CHECKPOINT = os.path.join(HERE, "g3full_v2_checkpoint.ndjson")
MAX_DIFF_PATHS = 8
PATH_TRUNC = 160
RUN_VERSION = "1.0.0"


def load_checkpoint(path: str) -> dict:
    """last-wins map case_id -> line for the existing checkpoint."""
    done = {}
    if not os.path.isfile(path):
        return done
    with open(path, "r", encoding="utf-8") as fh:
        for ln in fh:
            ln = ln.strip()
            if not ln:
                continue
            try:
                rec = json.loads(ln)
            except json.JSONDecodeError:
                continue  # torn tail line (crash mid-write) -> ignored
            done[rec.get("case_id")] = rec
    return done


def _dims(diffs) -> list:
    out = []
    for d in diffs or []:
        dim = d.get("dimension") if isinstance(d, dict) else None
        if dim and dim not in out:
            out.append(dim)
    return out


def _paths(diffs) -> list:
    out = []
    for d in diffs or []:
        p = d.get("path") if isinstance(d, dict) else None
        if p:
            out.append(str(p)[:PATH_TRUNC])
        if len(out) >= MAX_DIFF_PATHS:
            break
    return out


def compact_verdict(v: dict) -> dict:
    """compact a judge verdict (baseline or a mutant comparison)."""
    v = v or {}
    return {
        "status": v.get("status"),
        "semantic_status": v.get("semantic_status"),
        "diff_count": len(v.get("diffs") or []),
        "diff_dims": _dims(v.get("diffs")),
        "diff_paths": _paths(v.get("diffs")),
        "errors": [str(e)[:300] for e in (v.get("errors") or [])][:8],
        "inconclusive": [str(i)[:300] for i in (v.get("inconclusive") or [])][:8],
        "mirror": bool(v.get("mirror")),
    }


def compact_mutant(m: dict) -> dict:
    """compact one mutant record; keep audit detail for non-KILLED rows."""
    status = m.get("status")
    row = {
        "mid": m.get("mutation_id"),
        "op": m.get("operator"),
        "desc": (m.get("description") or "")[:160],
        "lineno": m.get("lineno"),
        "col": m.get("col_offset"),
        "status": status,
        "semantic_status": m.get("semantic_status"),
    }
    if status == "KILLED":
        row["diff_count"] = len(m.get("diffs") or [])
        row["diff_dims"] = _dims(m.get("diffs"))
    else:
        row["verdict"] = compact_verdict(m)
    if m.get("error"):
        row["error"] = str(m["error"])[:300]
    return row


def compact_report(report: dict, case: dict, dur_s: float) -> dict:
    fixes = report.get("generator_fixes") or []
    return {
        "run_version": RUN_VERSION,
        "case_id": report.get("case_id"),
        "entry_id": case.get("entry_id"),
        "run_status": report.get("status"),
        "tool": report.get("tool"),
        "tool_version": report.get("version"),
        "ts": datetime.now().astimezone().isoformat(timespec="seconds"),
        "dur_s": round(dur_s, 3),
        "pyc": (case.get("meta") or {}).get("pyc_rel"),
        "pyc_sha16": ((case.get("meta") or {}).get("pyc_sha256") or "")[:16],
        "pyc_sha_match": (case.get("meta") or {}).get("pyc_sha_match"),
        "product_rel": (case.get("meta") or {}).get("product_rel"),
        "product_sha16": (case.get("meta") or {}).get("product_sha16"),
        "generated": report.get("generated"),
        "generated_raw": report.get("generated_raw"),
        "selected": report.get("selected"),
        "operators": report.get("operators"),
        "identity_skipped": len(fixes),
        "generator_fixes": [
            {"op": g.get("operator") or g.get("op"),
             "desc": (g.get("description") or "")[:160],
             "reason": g.get("reason"),
             "text_identical": g.get("text_identical")}
            for g in fixes
        ],
        "baseline": compact_verdict(report.get("baseline")),
        "summary": report.get("summary"),
        "mutants": [compact_mutant(m) for m in (report.get("mutants") or [])],
    }


def main() -> int:
    t_run0 = time.monotonic()
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--manifest", default=DEFAULT_MANIFEST)
    ap.add_argument("--checkpoint", default=DEFAULT_CHECKPOINT)
    ap.add_argument("--limit", type=int, default=0,
                    help="process at most N pending cases (0 = all)")
    ap.add_argument("--only", default="",
                    help="comma-separated case_ids to restrict to (manifest order)")
    ap.add_argument("--max-mutants", type=int, default=25,
                    help="per-case mutant cap (bank convention: 25)")
    ap.add_argument("--shard", default="",
                    help="IDX:TOTAL -- only run cases whose manifest-order index "
                         "%% TOTAL == IDX; shards append to the SAME checkpoint "
                         "(one append-mode write per line, loader tolerates torn "
                         "lines) so the file stays the single resume record")
    args = ap.parse_args()

    with open(args.manifest, "r", encoding="utf-8-sig") as fh:
        manifest = json.load(fh)
    idx = manifest["case_index"]
    only = {s.strip() for s in args.only.split(",") if s.strip()}
    todo = [c for c in idx if c["decompile_ok"]]
    blocked = [c for c in idx if not c["decompile_ok"]]
    if args.shard:
        s_idx_s, s_total_s = args.shard.split(":")
        s_idx, s_total = int(s_idx_s), int(s_total_s)
        if not (0 <= s_idx < s_total):
            raise SystemExit("bad --shard %s" % args.shard)
        todo = [c for i, c in enumerate(todo) if i % s_total == s_idx]
    if only:
        todo = [c for c in todo if c["case_id"] in only]

    done = load_checkpoint(args.checkpoint)
    pending = [c for c in todo
               if (done.get(c["case_id"]) or {}).get("run_status") not in TERMINAL]
    if args.limit and args.limit > 0:
        pending = pending[:args.limit]

    print("[run] root=%s" % ROOT, flush=True)
    print("[run] python=%s" % sys.version.replace("\n", " "), flush=True)
    print("[run] git_head=%s" % manifest.get("git_head"), flush=True)
    print("[run] mutation_test=%s semantic_diff=%s" % (mt.TOOL_VERSION, sd.TOOL_VERSION),
          flush=True)
    print("[run] cases total=%d ready=%d blocked_by_decompile=%d" %
          (len(idx), len(todo), len(blocked)), flush=True)
    print("[run] checkpoint=%s" % args.checkpoint, flush=True)
    print("[run] already done=%d pending=%d (limit=%s only=%d)" %
          (len(done), len(pending), args.limit or "all", len(only)), flush=True)

    n_done = 0
    n_err = 0
    statuses = {}
    ck = open(args.checkpoint, "a", encoding="utf-8", newline="\n")
    try:
        for c in pending:
            cid = c["case_id"]
            case_path = os.path.join(ROOT, c["case_file"])
            t0 = time.monotonic()
            try:
                with open(case_path, "r", encoding="utf-8-sig") as fh:
                    case = json.load(fh)
                product_source = case["product"]["source"]
                if not os.path.isfile(product_source):
                    raise RuntimeError("product source missing: %s (re-run "
                                       "g3full_v2_build.py)" % product_source)
                report = mt.run_mutations(case, product_source,
                                          max_mutants=args.max_mutants)
                line = compact_report(report, case, time.monotonic() - t0)
            except BaseException:
                n_err += 1
                tb = traceback.format_exc()
                line = {
                    "run_version": RUN_VERSION,
                    "case_id": cid,
                    "entry_id": c.get("entry_id"),
                    "run_status": "RUN_ERROR",
                    "ts": datetime.now().astimezone().isoformat(timespec="seconds"),
                    "dur_s": round(time.monotonic() - t0, 3),
                    "error": tb[-2000:],
                }
                report = None
            ck.write(json.dumps(line, ensure_ascii=False, separators=(",", ":")) + "\n")
            ck.flush()
            n_done += 1
            rs = line.get("run_status")
            statuses[rs] = statuses.get(rs, 0) + 1
            el = time.monotonic() - t_run0
            if report is not None:
                s = report.get("summary") or {}
                print("[run] %4d/%d %-22s %-16s K=%-3s M=%-2s E=%-2s I=%-2s G=%-2s "
                      "%6.1fs elapsed=%7.0fs" %
                      (n_done, len(pending), cid, rs,
                       s.get("KILLED"), s.get("MISSED"), s.get("EQUIVALENT"),
                       s.get("INCONCLUSIVE"), s.get("ERROR"),
                       line.get("dur_s") or 0.0, el), flush=True)
            else:
                print("[run] %4d/%d %-22s %-16s RUN_ERROR %s" %
                      (n_done, len(pending), cid, rs,
                       (line.get("error") or "").strip().splitlines()[-1:]),
                      flush=True)
    finally:
        ck.close()

    el = time.monotonic() - t_run0
    print("[run] finished: processed=%d errors=%d statuses=%s wall=%.1fs" %
          (n_done, n_err, json.dumps(statuses), el), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
