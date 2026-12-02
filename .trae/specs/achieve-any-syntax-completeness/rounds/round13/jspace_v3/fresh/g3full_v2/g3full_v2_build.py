#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""G3 mutation gate, full rerun V2 -- build step (r226, 2026-12-02).

Reproducible in-repo tooling that replaces the lost
``D:/temp/opencode/cl_layout/g3full/g3full_build.py`` tooling of the
2026-11-17 bank run:

  1. recompute the population from the frozen b275 judgment space
     (non-excluded entries that carry ``input_model.calls``);
  2. verify the space sha256 and every unique pyc's on-disk sha256
     against the sha recorded in the space (drift is registered, never
     silently accepted);
  3. decompile every unique pyc exactly once with the SAME decompile
     entry the frozen semantic gate uses
     (``tools/completeness/semantic_runner.decompile`` =>
     ``[sys.executable, -X, utf8, ROOT/pycdc.py, pyc, -o, product]``,
     cwd=ROOT), recording per-pyc sha256 and product-source sha16;
  4. write one case json per population entry (original pyc + product
     source + calls, the bank case convention) into
     ``test_repros/stage3_scratch/_g3f_cases/`` (temp, ``_g3f_`` prefix)
     and a build manifest (committed) with the full audit trail.

This script only reads the judgment space, ``tools/`` and ``core/``; it
never modifies them.  Bank documents under ``gate_gap/`` are read-only.

Usage:
    D:/Python/python.exe -X utf8 g3full_v2_build.py
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from datetime import datetime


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

import semantic_runner  # noqa: E402  (frozen semantic gate module, read-only)

SPACE = os.path.join(ROOT, ".trae", "specs", "achieve-any-syntax-completeness",
                     "rounds", "round13", "jspace_v3", "fresh",
                     "judgment_space_v3m_b275.json")
SPACE_SHA256_EXPECTED = ("1e5b789949c679122aa807e95340aeb7a6c59e0f187027e6c0034"
                         "96eaa71d6fe")
STAGE = os.path.join(ROOT, "test_repros", "stage3_scratch")
CASES_DIR = os.path.join(STAGE, "_g3f_cases")
PRODUCTS_DIR = os.path.join(STAGE, "_g3f_products")
DECOMPILER = os.path.join(ROOT, "pycdc.py")
DECOMPILE_TIMEOUT_S = 20.0
CASE_TIMEOUT_S = 20          # frozen gate default (semantic_runner --timeout 20)
MAX_MUTANTS = 25             # bank cap (G3_FULL_RUN.md / round9 samples)
MANIFEST_OUT = os.path.join(HERE, "g3full_v2_build_manifest.json")
BUILD_VERSION = "1.0.0"


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def norm_rel(path: str) -> str:
    return os.path.relpath(path, ROOT).replace("\\", "/")


def has_calls(entry: dict) -> bool:
    im = entry.get("input_model")
    return (isinstance(im, dict) and isinstance(im.get("calls"), list)
            and len(im["calls"]) > 0)


def main() -> int:
    t_build0 = time.monotonic()
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--skip-decompile", action="store_true",
                    help="reuse existing product sources; only verify+write cases/manifest")
    args = ap.parse_args()

    stamp = datetime.now().astimezone().isoformat(timespec="seconds")
    print("[build] root      :", ROOT)
    print("[build] space     :", SPACE)
    print("[build] stage     :", STAGE)

    # ---- 0. space integrity -------------------------------------------
    space_sha = sha256_file(SPACE)
    if space_sha != SPACE_SHA256_EXPECTED:
        raise SystemExit("judgment space sha256 mismatch: %s (expected %s)"
                         % (space_sha, SPACE_SHA256_EXPECTED))
    print("[build] space sha verified:", space_sha[:16])

    with open(SPACE, "r", encoding="utf-8-sig") as fh:
        space = json.load(fh)
    entries = space["entries"]

    # ---- 1. population recompute (independent, from the space) ---------
    population = [e for e in entries if not e.get("excluded") and has_calls(e)]
    excluded = [e for e in entries if e.get("excluded")]
    nonex = [e for e in entries if not e.get("excluded")]
    nonex_no_calls = [e for e in nonex if not has_calls(e)]
    kinds, seeds, eps = {}, {}, {}
    calls_all_strings = True
    for e in population:
        im = e["input_model"]
        kinds[im.get("kind")] = kinds.get(im.get("kind"), 0) + 1
        seeds[im.get("seed")] = seeds.get(im.get("seed"), 0) + 1
        eps[e.get("entrypoint")] = eps.get(e.get("entrypoint"), 0) + 1
        if not all(isinstance(c, str) and c.strip() for c in im["calls"]):
            calls_all_strings = False
    pycs = {}
    for e in population:
        pycs.setdefault(e["pyc"], []).append(e["id"])
    unique_pycs = sorted(pycs, key=lambda p: p.replace("\\", "/"))
    pop_stats = {
        "space_total": len(entries),
        "space_excluded": len(excluded),
        "space_non_excluded": len(nonex),
        "population_non_excluded_with_calls": len(population),
        "population_non_excluded_without_calls": len(nonex_no_calls),
        "unique_pycs": len(unique_pycs),
        "input_model_kind": kinds,
        "input_model_seed": seeds,
        "entrypoint": eps,
        "calls_all_nonempty_strings": calls_all_strings,
        "dup_entry_ids": len(population) - len({e["id"] for e in population}),
    }
    print("[build] population:", json.dumps(pop_stats, ensure_ascii=False))

    # ---- 2. per-pyc verification ---------------------------------------
    pyc_records = []
    for rel in unique_pycs:
        abs_p = rel if os.path.isabs(rel) else os.path.join(ROOT, rel)
        space_shas = sorted({e["pyc_sha256"] for e in population if e["pyc"] == rel})
        rec = {
            "pyc": norm_rel(abs_p) if os.path.isfile(abs_p) else rel,
            "abs": abs_p,
            "exists": os.path.isfile(abs_p),
            "space_sha256": space_shas[0] if space_shas else None,
            "sha256": None,
            "sha_match": None,
            "size": None,
            "mtime": None,
            "changed_after_bank_run_2026_11_17": None,
            "user_entries": len(pycs[rel]),
        }
        if rec["exists"]:
            rec["sha256"] = sha256_file(abs_p)
            rec["sha_match"] = bool(space_shas) and rec["sha256"] in space_shas
            rec["size"] = os.path.getsize(abs_p)
            mtime = datetime.fromtimestamp(os.path.getmtime(abs_p)).astimezone()
            rec["mtime"] = mtime.isoformat(timespec="seconds")
            # the bank G3 full run executed 2026-11-17 (G3_FULL_RUN.md); a pyc
            # with an mtime after that date is not the artifact the bank run
            # judged, and must be flagged in the manifest and the report.
            rec["changed_after_bank_run_2026_11_17"] = mtime.date().isoformat() > "2026-11-17"
        pyc_records.append(rec)
    missing = [r["pyc"] for r in pyc_records if not r["exists"]]
    sha_mismatch = [r["pyc"] for r in pyc_records if r["exists"] and not r["sha_match"]]
    print("[build] pyc missing=%d sha_mismatch=%d %s"
          % (len(missing), len(sha_mismatch), sha_mismatch))

    # ---- 3. decompile every unique pyc once (frozen gate entry) --------
    os.makedirs(PRODUCTS_DIR, exist_ok=True)
    product_by_pyc = {}
    for idx, rec in enumerate(pyc_records):
        base = os.path.splitext(os.path.basename(rec["pyc"]))[0]
        product_abs = os.path.join(PRODUCTS_DIR, "p%03d_%s.py" % (idx, base))
        rec["product_abs"] = product_abs
        rec["product_rel"] = norm_rel(product_abs)
        if not rec["exists"]:
            rec["decompile"] = {"ok": False, "note": "pyc missing on disk",
                                "command": None, "duration_s": None,
                                "product_sha256": None, "product_sha16": None,
                                "product_bytes": None, "product_lines": None}
            product_by_pyc[rec["pyc"]] = rec
            continue
        if args.skip_decompile and os.path.isfile(product_abs) and os.path.getsize(product_abs) > 0:
            ok, cmd, note = True, "reused existing product (skip-decompile)", ""
            dt = 0.0
        else:
            t0 = time.monotonic()
            ok, cmd, note = semantic_runner.decompile(
                rec["abs"], product_abs, DECOMPILER, DECOMPILE_TIMEOUT_S)
            dt = time.monotonic() - t0
        dec = {"ok": bool(ok), "command": cmd, "note": (note or "")[-1000:],
               "duration_s": round(dt, 3)}
        if ok:
            dec["product_sha256"] = sha256_file(product_abs)
            dec["product_sha16"] = dec["product_sha256"][:16]
            with open(product_abs, "r", encoding="utf-8", errors="replace") as fh:
                text = fh.read()
            dec["product_bytes"] = len(text.encode("utf-8"))
            dec["product_lines"] = len(text.splitlines())
        else:
            dec["product_sha256"] = None
            dec["product_sha16"] = None
            dec["product_bytes"] = None
            dec["product_lines"] = None
        rec["decompile"] = dec
        product_by_pyc[rec["pyc"]] = rec
        print("[build] decompile %3d/%d ok=%s %6.2fs %s -> %s"
              % (idx + 1, len(pyc_records), ok, dt, rec["pyc"], rec["product_rel"]))
    decomp_fail = [r["pyc"] for r in pyc_records if not r["decompile"]["ok"]]
    print("[build] decompile failures: %d %s" % (len(decomp_fail), decomp_fail))

    # ---- 4. case jsons (bank convention: original pyc + product source
    #         + calls) ----------------------------------------------------
    os.makedirs(CASES_DIR, exist_ok=True)
    case_index = []
    n_cases = 0
    for e in population:
        rec = product_by_pyc[e["pyc"]]
        dec = rec["decompile"]
        case_id = "G3V2-" + e["id"]
        case = {
            "case_id": case_id,
            "entry_id": e["id"],
            "original": {"pyc": rec["abs"]},
            "product": {"source": rec["product_abs"]},
            "entrypoint": "module",
            "call_exprs": list(e["input_model"]["calls"]),
            "args": [],
            "kwargs": {},
            "seed": e["input_model"].get("seed", 0),
            "timeout_s": CASE_TIMEOUT_S,
            "_base": ROOT,
            "meta": {
                "space": SPACE,
                "pyc_rel": rec["pyc"],
                "pyc_sha256": rec["sha256"],
                "pyc_sha256_space": rec["space_sha256"],
                "pyc_sha_match": rec["sha_match"],
                "product_rel": rec["product_rel"],
                "product_sha256": dec["product_sha256"],
                "product_sha16": dec["product_sha16"],
                "decompile_ok": dec["ok"],
                "decompile_note": dec["note"],
                "input_model_kind": e["input_model"].get("kind"),
                "input_model_seed": e["input_model"].get("seed"),
            },
        }
        case_path = os.path.join(CASES_DIR, case_id + ".json")
        with open(case_path, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(case, fh, ensure_ascii=False, indent=1)
            fh.write("\n")
        n_cases += 1
        case_index.append({
            "order": n_cases,
            "case_id": case_id,
            "entry_id": e["id"],
            "case_file": norm_rel(case_path),
            "pyc": rec["pyc"],
            "product_sha16": dec["product_sha16"],
            "decompile_ok": dec["ok"],
        })
    print("[build] cases written: %d -> %s" % (n_cases, norm_rel(CASES_DIR)))

    # ---- 5. build manifest ---------------------------------------------
    def tool_sha(rel: str) -> dict:
        p = os.path.join(ROOT, rel)
        s = sha256_file(p)
        return {"path": rel, "sha256": s, "sha16": s[:16], "bytes": os.path.getsize(p)}

    try:
        head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                              capture_output=True, text=True, timeout=30).stdout.strip()
    except Exception as exc:  # pragma: no cover
        head = "unavailable: %s" % exc
    manifest = {
        "tool": "g3full_v2_build",
        "version": BUILD_VERSION,
        "built_at": stamp,
        "built_at_epoch": time.time(),
        "repo_root": ROOT,
        "git_head": head,
        "python": sys.version.replace("\n", " "),
        "space": {
            "path": norm_rel(SPACE),
            "sha256": space_sha,
            "sha16": space_sha[:16],
            "sha_verified_equal_expected": space_sha == SPACE_SHA256_EXPECTED,
        },
        "frozen_entry": {
            "decompile": "tools/completeness/semantic_runner.decompile(pyc, product, decompiler, timeout)",
            "command_template": "[sys.executable, -X, utf8, ROOT/pycdc.py, <pyc>, -o, <product>] (cwd=ROOT)",
            "decompiler": tool_sha("pycdc.py"),
            "semantic_runner": tool_sha("tools/completeness/semantic_runner.py"),
            "semantic_diff": tool_sha("tools/completeness/semantic_diff.py"),
            "mutation_test": tool_sha("tools/completeness/mutation_test.py"),
            "decompile_timeout_s": DECOMPILE_TIMEOUT_S,
        },
        "policy": {
            "population": "b275 non-excluded entries with input_model.calls",
            "case_convention": "original pyc + product source + calls (bank G3 case convention)",
            "max_mutants": MAX_MUTANTS,
            "case_timeout_s": CASE_TIMEOUT_S,
            "entrypoint": "module",
            "seed": "input_model.seed (all 0)",
        },
        "population": pop_stats,
        "pyc_verification": {
            "unique_pycs": len(pyc_records),
            "missing": missing,
            "sha_mismatch_vs_space": sha_mismatch,
            "changed_after_bank_run_2026_11_17": [r["pyc"] for r in pyc_records
                                                  if r.get("changed_after_bank_run_2026_11_17")],
        },
        "pycs": pyc_records,
        "decompile_summary": {
            "attempted": len(pyc_records),
            "ok": sum(1 for r in pyc_records if r["decompile"]["ok"]),
            "failed": decomp_fail,
            "total_duration_s": round(sum(r["decompile"]["duration_s"] or 0.0
                                          for r in pyc_records), 3),
        },
        "case_count": n_cases,
        "cases_ready": sum(1 for c in case_index if c["decompile_ok"]),
        "cases_blocked_by_decompile": [c["case_id"] for c in case_index
                                       if not c["decompile_ok"]],
        "case_index": case_index,
        "stage_dirs": {
            "cases": norm_rel(CASES_DIR),
            "products": norm_rel(PRODUCTS_DIR),
            "note": "temp artifacts (_g3f_ prefix, gitignored scratch); rebuild with g3full_v2_build.py to regenerate",
        },
    }
    with open(MANIFEST_OUT, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    dt = time.monotonic() - t_build0
    print("[build] manifest -> %s (%d bytes, build %.1fs)"
          % (norm_rel(MANIFEST_OUT), os.path.getsize(MANIFEST_OUT), dt))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
