#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""G4 v5 tracer: predicate-aware replay of the FULL current corpus (v8 chain).

Why this file exists
--------------------
``traces_v4.json`` replayed the *old* corpus: 131 pycs of the round13-era
judgment space against ``universe_v4.json`` (344 rules).  The banked v8 judge
chain (``test_repros/stage3_scratch/proof_records_stage3_b1_v8.json``,
rule_proof_check 1.4.0) measured a new, larger corpus -- 207 distinct pycs /
1632 J entries (``judgment_space_stage3_b1_v8.json``) -- and that corpus was
never traced.  The banked G4 rehearsal therefore reads ``empty_cov=82`` with
38 proved-but-uncovered rules: an artifact of replaying the old 131-pyc
corpus, not of the current proof state.

This tracer renews the trace layer (v5):

    universe  = .../round13/rows/universe_v6_rebased.json   (264 rules)
    jspace    = test_repros/stage3_scratch/judgment_space_stage3_b1_v8.json
    pipelines = region + legacy_v2 -- exactly the per-pyc measurement the
                banked v8 judge run drove (``also_legacy=true``)

Per J entry it records, for that entry's pyc run:

    rules_true        rules whose predicate measured TRUE at least once
    rules_false       rules whose predicate measured false at least once
    rules_evaluated   union of the two
    rule_ids          == rules_true (the predicate-aware hit list; the field
                      ``rule_manifest._trace_map`` reads)

Predicate rebuilding + evaluation are IMPORTED from
``tools/completeness/rule_proof_check.py`` (``build_rule_index``,
``_scan_file``, ``Measurer``); no predicate logic is re-implemented here.
This file only (i) drives the 207 runs with the same per-pipeline failure
semantics the judge uses, (ii) keeps an executed-code-object inventory
(import phase + runs), and (iii) writes the outputs.

Failure semantics match ``rule_proof_check.run_measurement`` exactly: both
pipelines run inside ONE begin_run/end_run window per pyc; a failing pipeline
is recorded verbatim as a partial failure and the run still counts; a run
whose pipelines both fail still calls end_run() and counts as a run; a
marshal-level failure fails the run without calling end_run().

Checkpoint / resume
-------------------
Progress is persisted per PYC RUN to an append-only JSONL checkpoint
(``--checkpoint``, default ``traces_v5_checkpoint.jsonl`` next to --out).
Every J entry maps to exactly one pyc run, so skipping a completed run skips
all its entries.  One line per run stores: rules_true / rules_false lists,
the per-rule evaluation delta [evals, trues, falses, errors] of that run, the
inventory delta, the pipeline failures, the classification and the timing.  A
rerun loads the checkpoint, restores the cumulative counters (per-rule
evaluations, per-pyc truth sets, inventory, run/partial failures, timings),
and skips every pyc already recorded.  The header line pins a signature
(tool version, pipelines, sha256 of the universe, the jspace, of
``rule_proof_check.py`` and of every anchor file); a mismatched or corrupt
checkpoint restarts from scratch.  Import-phase evaluations are never part of
run deltas, so the import phase is counted exactly once no matter how many
processes the replay took.  ``--restart`` forces a fresh checkpoint.

Output (read-only inputs; new files only):

    --out            traces_v5.json
    --inventory-out  trace_inventory_v5.json
    --checkpoint     traces_v5_checkpoint.jsonl (working file; keep or delete)

CLI (cwd = repo root):

    python -X utf8 .trae/specs/achieve-any-syntax-completeness/rounds/round13/jspace_v3/fresh/gate_g4/trace_g4_v5.py \
        --universe .trae/specs/achieve-any-syntax-completeness/rounds/round13/rows/universe_v6_rebased.json \
        --jspace test_repros/stage3_scratch/judgment_space_stage3_b1_v8.json \
        --traces-v4 .trae/specs/achieve-any-syntax-completeness/rounds/round13/jspace_v3/fresh/gate_g4/traces_v4.json \
        --out .trae/specs/achieve-any-syntax-completeness/rounds/round13/jspace_v3/fresh/gate_g4/traces_v5.json \
        --inventory-out .trae/specs/achieve-any-syntax-completeness/rounds/round13/jspace_v3/fresh/gate_g4/trace_inventory_v5.json

It never modifies tools/ or core/.
"""

from __future__ import annotations

import argparse
import collections
import hashlib
import json
import marshal
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL_VERSION = "1.0.0"
TRACE_TOOL = "g4-predicate-aware-trace"
PIPELINES = ["region", "legacy_v2"]


# --------------------------------------------------------------------------- #
# helpers (path/io only -- no predicate logic)
# --------------------------------------------------------------------------- #
def repo_root(start):
    cur = os.path.abspath(start)
    while not os.path.isdir(os.path.join(cur, "core", "cfg")):
        parent = os.path.dirname(cur)
        if parent == cur:
            raise SystemExit("cannot locate repo root (no core/cfg above %s)" % start)
        cur = parent
    return cur


def load(path):
    with open(path, "r", encoding="utf-8-sig") as fh:
        return json.load(fh)


def write_json(path, data, indent=1):
    if not path:
        return
    directory = os.path.dirname(os.path.abspath(path))
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=indent)
        fh.write("\n")


def file_sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# --------------------------------------------------------------------------- #
# measurer: rule_proof_check.Measurer + executed code-object inventory
# --------------------------------------------------------------------------- #
def make_measurer_class(rpc):
    class InventoryMeasurer(rpc.Measurer):
        """Same predicate evaluation as the judge's Measurer; also notes which
        code objects of the anchor files actually ran (import phase + runs)."""

        def __init__(self, candidates_by_line, candidates, watch_files):
            rpc.Measurer.__init__(self, candidates_by_line, candidates)
            self.watch_files = {f for f in watch_files}
            # file -> { "<co_name>@<co_firstlineno>": {"name","firstlineno","phases"} }
            self.keyed = {}
            self.seen_code = set()          # id(code) already recorded
            self.held = []                  # strong refs, prevents id reuse
            self.phase = "run"
            self.import_files = set()
            self.run_files = set()

        # -- inventory ------------------------------------------------------ #
        def _record(self, code):
            slot = id(code)
            if slot in self.seen_code:
                return
            self.seen_code.add(slot)
            self.held.append(code)
            try:
                f = rpc.norm(code.co_filename)
            except BaseException:
                return
            if f not in self.watch_files:
                return
            bucket = self.keyed.setdefault(f, {})
            key = "%s@%d" % (code.co_name, code.co_firstlineno)
            entry = bucket.get(key)
            if entry is None:
                entry = {"name": code.co_name, "firstlineno": code.co_firstlineno,
                         "phases": []}
                bucket[key] = entry
            if self.phase not in entry["phases"]:
                entry["phases"].append(self.phase)
            (self.import_files if self.phase == "import" else self.run_files).add(f)

        # -- trace hooks ---------------------------------------------------- #
        def global_trace(self, frame, event, arg):
            if event != "call":
                return None
            self._record(frame.f_code)
            if self._code_map(frame.f_code) is None:
                return None
            return self.local_trace

        # -- run control ---------------------------------------------------- #
        def begin_phase(self, pyc, phase="run"):
            self.phase = phase
            self.begin_run(pyc)

        def discard_run(self):
            """Drop the counters of a phase that is not a J entry run."""
            self.current_pyc = None
            self.run_resolved = set()
            self.run_true = collections.Counter()
            self.run_false = collections.Counter()
            self.run_true_ev = {}
            self.run_false_ev = {}

    return InventoryMeasurer


# --------------------------------------------------------------------------- #
# checkpoint helpers (JSONL, append-only, resume-safe)
# --------------------------------------------------------------------------- #
def counters_snapshot(meas):
    return (dict(meas.evaluations), dict(meas.evaluations_true),
            dict(meas.evaluations_false), dict(meas.errors))


def eval_delta(meas, prev):
    """Per-rule evaluation delta of one run: {rule_id: [evals, trues, falses, errors]}."""
    delta = {}
    rids = set(meas.evaluations) | set(prev[0])
    for rid in rids:
        d = [meas.evaluations.get(rid, 0) - prev[0].get(rid, 0),
             meas.evaluations_true.get(rid, 0) - prev[1].get(rid, 0),
             meas.evaluations_false.get(rid, 0) - prev[2].get(rid, 0),
             meas.errors.get(rid, 0) - prev[3].get(rid, 0)]
        if any(d):
            delta[rid] = d
    return delta


def inventory_snapshot(meas):
    return {f: {k: len(e["phases"]) for k, e in bucket.items()}
            for f, bucket in meas.keyed.items()}


def inventory_delta(meas, prev):
    """Entries created or phase-extended since `prev` (full phase list each)."""
    out = {}
    for f, bucket in meas.keyed.items():
        pb = prev.get(f) or {}
        changed = []
        for key, e in bucket.items():
            if key not in pb or len(e["phases"]) != pb[key]:
                changed.append({"name": e["name"], "firstlineno": e["firstlineno"],
                                "phases": sorted(e["phases"])})
        if changed:
            out[f] = changed
    return out


def merge_inventory(meas, inv, import_files, run_files):
    """Idempotent merge of a checkpoint line's inventory into the measurer."""
    for f, entries in (inv or {}).items():
        bucket = meas.keyed.setdefault(f, {})
        for e in entries:
            key = "%s@%d" % (e["name"], e["firstlineno"])
            cur = bucket.get(key)
            if cur is None:
                bucket[key] = {"name": e["name"], "firstlineno": e["firstlineno"],
                               "phases": sorted(e["phases"])}
            else:
                for ph in e["phases"]:
                    if ph not in cur["phases"]:
                        cur["phases"].append(ph)
    meas.import_files.update(import_files or [])
    meas.run_files.update(run_files or [])


def load_checkpoint(path, signature):
    """Return {'header':..., 'lines':[...], 'truncated_last':bool} or None."""
    if not path or not os.path.isfile(path):
        return None
    with open(path, "r", encoding="utf-8") as fh:
        parts = fh.read().splitlines()
    header = None
    lines = []
    truncated_last = False
    for i, line in enumerate(parts):
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
        except ValueError:
            if i == len(parts) - 1:
                truncated_last = True   # killed mid-write; drop the tail
                break
            print("[trace_g4_v5] checkpoint corrupt at line %d -- restarting"
                  % (i + 1), flush=True)
            return None
        if header is None:
            if obj.get("kind") != "header":
                print("[trace_g4_v5] checkpoint has no header -- restarting", flush=True)
                return None
            header = obj
            continue
        lines.append(obj)
    if header is None or header.get("signature") != signature:
        print("[trace_g4_v5] checkpoint signature mismatch -- restarting", flush=True)
        return None
    return {"header": header, "lines": lines, "truncated_last": truncated_last}


def dump_line(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "\n"


# --------------------------------------------------------------------------- #
# main
# --------------------------------------------------------------------------- #
def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="G4 predicate-aware tracer (v5)")
    parser.add_argument("--universe", required=True)
    parser.add_argument("--jspace", required=True)
    parser.add_argument("--traces-v4", default="")
    parser.add_argument("--out", required=True)
    parser.add_argument("--inventory-out", default="")
    parser.add_argument("--checkpoint", default="")
    parser.add_argument("--restart", action="store_true",
                        help="ignore and truncate an existing checkpoint")
    parser.add_argument("--quiet", action="store_true")
    parser.add_argument("--version", action="version", version=TOOL_VERSION)
    args = parser.parse_args(argv)

    args.universe = os.path.abspath(args.universe)
    args.jspace = os.path.abspath(args.jspace)
    args.out = os.path.abspath(args.out)
    args.traces_v4 = os.path.abspath(args.traces_v4) if args.traces_v4 else ""
    if args.inventory_out:
        args.inventory_out = os.path.abspath(args.inventory_out)
    if not args.checkpoint:
        args.checkpoint = os.path.join(os.path.dirname(args.out),
                                       "traces_v5_checkpoint.jsonl")
    args.checkpoint = os.path.abspath(args.checkpoint)

    root = repo_root(HERE)
    for path in (root, os.path.join(root, "tools", "completeness")):
        if path not in sys.path:
            sys.path.insert(0, path)
    os.chdir(root)

    import rule_proof_check as rpc          # predicate rebuilding + evaluation
    InventoryMeasurer = make_measurer_class(rpc)

    universe = load(args.universe)
    jspace = load(args.jspace)
    rules = universe.get("rules") or []
    rule_by_id = {r["rule_id"]: r for r in rules}

    # ---- rebuild the same candidates the judge builds --------------------- #
    _by_key, by_position = rpc.build_rule_index(universe)
    anchor_files = sorted({f for (f, _l, _k, _s) in by_position})
    candidates, unmapped = [], []
    parse_errors = {}
    for path in anchor_files:
        try:
            rpc._scan_file(path, by_position, candidates, unmapped)
        except BaseException as exc:
            parse_errors[path] = "%s: %s" % (type(exc).__name__, exc)
    candidates_by_line = collections.defaultdict(list)
    located = collections.Counter()
    for cand in candidates:
        candidates_by_line[(cand.file, cand.line)].append(cand)
        located[cand.rule_id] += 1

    meas = InventoryMeasurer(candidates_by_line, candidates, set(anchor_files))

    # ---- entry -> pyc map (same grouping the judge uses) ------------------ #
    entries = jspace.get("entries") or []
    entries_by_pyc = collections.OrderedDict()
    for entry in entries:
        pyc = str(entry.get("pyc") or "").replace("\\", "/")
        if pyc:
            entries_by_pyc.setdefault(pyc, []).append(entry)
    entry_by_id = {e["id"]: e for e in entries if e.get("id")}

    # ---- checkpoint signature --------------------------------------------- #
    signature = {
        "tool": TRACE_TOOL,
        "version": TOOL_VERSION,
        "pipelines": list(PIPELINES),
        "universe_sha256": file_sha256(args.universe),
        "jspace_sha256": file_sha256(args.jspace),
        "rule_proof_check_sha256": file_sha256(rpc.__file__),
        "rule_proof_check_version": rpc.TOOL_VERSION,
        "anchor_files_sha256": {f: file_sha256(f) for f in anchor_files},
    }

    state = None
    if not args.restart:
        state = load_checkpoint(args.checkpoint, signature)

    done = {}                 # pyc -> last checkpoint line (any class)
    run_failures = {}
    partial_failures = {}
    run_timing = {}
    runs = 0
    checkpoint_lines = 0
    if state is not None:
        checkpoint_lines = len(state["lines"])
        for line in state["lines"]:
            kind = line.get("kind")
            if kind == "import":
                merge_inventory(meas, line.get("inventory"),
                                line.get("import_files"), line.get("run_files"))
                continue
            if kind != "run":
                continue
            pyc = line["pyc"]
            done[pyc] = line
            for rid, d in (line.get("eval_delta") or {}).items():
                meas.evaluations[rid] += d[0]
                meas.evaluations_true[rid] += d[1]
                meas.evaluations_false[rid] += d[2]
                meas.errors[rid] += d[3]
            merge_inventory(meas, line.get("inventory"),
                            line.get("import_files"), line.get("run_files"))
            runs += line.get("runs", 0)
            if line.get("timing") is not None:
                run_timing[pyc] = line["timing"]
            cls = line.get("class")
            if cls == "missing":
                run_failures[pyc] = "pyc_missing"
            elif cls == "marshal_failed":
                run_failures[pyc] = "; ".join(line.get("failures") or [])
            else:                       # ok / partial / failed (end_run'd)
                meas.pyc_true[pyc] = set(line.get("rules_true") or [])
                meas.pyc_false_counts[pyc] = {rid: 1 for rid in (line.get("rules_false") or [])}
                if cls == "failed":
                    run_failures[pyc] = "; ".join(line.get("failures") or [])
                elif cls == "partial":
                    partial_failures[pyc] = "; ".join(line.get("failures") or [])
        if state["truncated_last"]:
            with open(args.checkpoint, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(dump_line(state["header"]))
                for obj in state["lines"]:
                    fh.write(dump_line(obj))
                fh.flush()
                os.fsync(fh.fileno())

    if not args.quiet:
        print("[trace_g4_v5] universe_rules=%d jspace_entries=%d distinct_pycs=%d "
              "candidates_located=%d/%d anchor_files=%d"
              % (len(rules), len(entries), len(entries_by_pyc), len(located),
                 len(rules), len(anchor_files)), flush=True)
        print("[trace_g4_v5] checkpoint: %s restored_lines=%d restored_runs=%d "
              "pending_pycs=%d"
              % (os.path.basename(args.checkpoint), checkpoint_lines, runs,
                 len(entries_by_pyc) - len(done)), flush=True)

    # ---- open the checkpoint for append ----------------------------------- #
    ckpt_dir = os.path.dirname(args.checkpoint)
    if ckpt_dir:
        os.makedirs(ckpt_dir, exist_ok=True)
    if state is None:
        with open(args.checkpoint, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(dump_line({"kind": "header", "signature": signature,
                                "created": time.strftime("%Y-%m-%dT%H:%M:%S")}))
            fh.flush()
            os.fsync(fh.fileno())
    ckpt = open(args.checkpoint, "a", encoding="utf-8", newline="\n")

    def append_line(obj):
        ckpt.write(dump_line(obj))
        ckpt.flush()
        os.fsync(ckpt.fileno())

    # ---- phase 0: import the pipelines while the inventory is listening --- #
    started = time.perf_counter()
    import_prev = inventory_snapshot(meas)
    meas.begin_phase("__import__", phase="import")
    sys.settrace(meas.global_trace)
    try:
        from core.cfg import build_cfg
        from core.cfg.region_ast_generator import RegionASTGenerator
        from core.cfg.ast_converter import CFGASTConverter
        from core.cfg.code_generator import CFGCodeGenerator
        from core.cfg.ast_generator_v2 import generate_ast_v2
    finally:
        sys.settrace(None)
    meas.discard_run()
    append_line({"kind": "import",
                 "inventory": inventory_delta(meas, import_prev),
                 "import_files": sorted(meas.import_files),
                 "run_files": sorted(meas.run_files)})

    # ---- runs: both shipped pipelines per pyc, judge failure semantics ---- #
    new_runs = 0
    for pyc in sorted(entries_by_pyc):
        if pyc in done:
            continue
        if not os.path.isfile(pyc):
            run_failures[pyc] = "pyc_missing"
            line = {"kind": "run", "pyc": pyc, "class": "missing", "runs": 0,
                    "failures": [], "timing": None, "rules_true": [],
                    "rules_false": [], "eval_delta": {}, "inventory": {},
                    "import_files": sorted(meas.import_files),
                    "run_files": sorted(meas.run_files)}
            append_line(line)
            done[pyc] = line
            continue
        tick = time.perf_counter()
        failures = []
        cls = None
        rules_true_l, rules_false_l = [], []
        ev_delta, inv_delta = {}, {}
        try:
            with open(pyc, "rb") as fh:
                fh.read(16)
                code = marshal.load(fh)
            prev_c = counters_snapshot(meas)
            prev_i = inventory_snapshot(meas)
            meas.begin_phase(pyc, phase="run")
            try:
                sys.settrace(meas.global_trace)
                try:
                    cfg = build_cfg(code)
                    gen = RegionASTGenerator(
                        cfg, top_level_code=code if code.co_name == "<module>" else None)
                    ast_dict = gen.generate()
                    py_ast = CFGASTConverter().convert(ast_dict)
                    CFGCodeGenerator().generate(py_ast)
                finally:
                    sys.settrace(None)
            except BaseException as exc:
                failures.append("region: %s: %s" % (type(exc).__name__, exc))
            try:
                sys.settrace(meas.global_trace)
                try:
                    ast_dict_v2 = generate_ast_v2(build_cfg(code))
                    py_ast_v2 = CFGASTConverter().convert(ast_dict_v2)
                    CFGCodeGenerator().generate(py_ast_v2)
                finally:
                    sys.settrace(None)
            except BaseException as exc:
                failures.append("legacy_v2: %s: %s" % (type(exc).__name__, exc))
            meas.end_run()
            runs += 1
            new_runs += 1
            if len(failures) >= len(PIPELINES):
                cls = "failed"
                run_failures[pyc] = "; ".join(failures)
            elif failures:
                cls = "partial"
                partial_failures[pyc] = "; ".join(failures)
            else:
                cls = "ok"
            rules_true_l = sorted(meas.pyc_true.get(pyc, set()))
            rules_false_l = sorted(meas.pyc_false_counts.get(pyc, {}).keys())
            ev_delta = eval_delta(meas, prev_c)
            inv_delta = inventory_delta(meas, prev_i)
        except BaseException as exc:
            sys.settrace(None)
            cls = "marshal_failed"
            run_failures[pyc] = "%s: %s" % (type(exc).__name__, exc)
            failures = [run_failures[pyc]]
        timing = round(time.perf_counter() - tick, 3)
        run_timing[pyc] = timing
        line = {"kind": "run", "pyc": pyc, "class": cls,
                "runs": 1 if cls in ("ok", "partial", "failed") else 0,
                "failures": failures, "timing": timing,
                "rules_true": rules_true_l, "rules_false": rules_false_l,
                "eval_delta": ev_delta, "inventory": inv_delta,
                "import_files": sorted(meas.import_files),
                "run_files": sorted(meas.run_files)}
        append_line(line)
        done[pyc] = line
        if not args.quiet and new_runs and new_runs % 25 == 0:
            print("[trace_g4_v5] runs=%d/%d restored=%d"
                  % (runs, len(entries_by_pyc), checkpoint_lines), flush=True)
    ckpt.close()

    # ---- per-entry records ------------------------------------------------ #
    records = []
    true_pair_total = 0
    false_pair_total = 0
    for pyc, members in sorted(entries_by_pyc.items()):
        r_true = sorted(meas.pyc_true.get(pyc, set()))
        r_false = sorted(meas.pyc_false_counts.get(pyc, {}).keys())
        r_eval = sorted(set(r_true) | set(r_false))
        true_pair_total += len(r_true) * len(members)
        false_pair_total += len(r_false) * len(members)
        for member in sorted(members, key=lambda e: e["id"]):
            records.append({
                "entry_id": member["id"],
                "rules_true": r_true,
                "rules_false": r_false,
                "rules_evaluated": r_eval,
                # predicate-aware "hit" list, the field downstream tools read:
                # a rule is hit only when its predicate measured TRUE.
                "rule_ids": r_true,
                "pyc": pyc,
            })
    records.sort(key=lambda r: r["entry_id"])

    all_true = set()
    all_false = set()
    for rec in records:
        all_true.update(rec["rules_true"])
        all_false.update(rec["rules_false"])
    never_true = [r for r in rules if r["rule_id"] not in all_true]
    never_true_located = [r for r in never_true if located.get(r["rule_id"], 0)]
    not_located = [r for r in rules if not located.get(r["rule_id"], 0)]

    # ---- comparison with traces_v4 (old corpus, old universe) ------------- #
    comparison = {}
    if args.traces_v4:
        v4 = load(args.traces_v4)
        v4_recs = v4.get("records") or []
        v4_by_entry = {}
        v4_pairs = 0
        v4_hit = set()
        for item in v4_recs:
            eid = item.get("entry_id") or item.get("id")
            rids = sorted(set(item.get("rule_ids") or []))
            if not eid:
                continue
            v4_by_entry[eid] = rids
            v4_pairs += len(rids)
            v4_hit.update(rids)
        universe_ids = {r["rule_id"] for r in rules}
        v4_hit_uni = v4_hit & universe_ids
        v5_hit_uni = all_true & universe_ids
        v8_ids = {e["id"] for e in entries}
        v4_pyc_true = collections.defaultdict(set)
        for item in v4_recs:
            p4 = str(item.get("pyc") or "").replace("\\", "/")
            if p4:
                v4_pyc_true[p4].update(item.get("rules_true") or [])
        shared = sorted(set(v4_pyc_true) & set(entries_by_pyc))
        per_pyc_changed = {}
        pairs_gained = pairs_lost = 0
        for pyc in shared:
            v4t = v4_pyc_true[pyc] & universe_ids
            v5t = meas.pyc_true.get(pyc, set())
            gained = sorted(v5t - v4t)
            lost = sorted(v4t - v5t)
            if gained or lost:
                per_pyc_changed[pyc] = {"gained": gained, "lost": lost}
            pairs_gained += len(gained)
            pairs_lost += len(lost)
        comparison = {
            "traces_v4_path": args.traces_v4.replace("\\", "/"),
            "traces_v4_records": len(v4_recs),
            "traces_v4_entries": len(v4_by_entry),
            "traces_v4_distinct_pycs": len(v4_pyc_true),
            "traces_v4_rule_id_pairs_per_entry": v4_pairs,
            "traces_v4_summary_echo": {k: (v4.get("summary") or {}).get(k) for k in (
                "distinct_pyc_runs", "distinct_pyc", "entries", "rules_total",
                "rules_hit_true", "empty_cov_true")},
            "universe_rules": len(universe_ids),
            "v4_rules_hit_within_rebased_universe": len(v4_hit_uni),
            "v5_rules_hit_true": len(all_true),
            "rules_hit_delta": len(all_true) - len(v4_hit_uni),
            "empty_cov_v4_effective": len(universe_ids) - len(v4_hit_uni),
            "empty_cov_v5": len(never_true),
            "newly_covered_rules": sorted(v5_hit_uni - v4_hit_uni),
            "newly_uncovered_rules": sorted(v4_hit_uni - v5_hit_uni),
            "stale_rule_ids_outside_rebased_universe": sorted(v4_hit - universe_ids),
            "stale_entry_ids_not_in_v8_jspace": sorted(set(v4_by_entry) - v8_ids),
            "v8_entries_never_traced_by_v4": len(v8_ids - set(v4_by_entry)),
            "shared_pycs": len(shared),
            "run_rule_pairs_on_shared_pycs": {
                "gained_in_v5": pairs_gained,
                "lost_in_v5": pairs_lost,
                "changed_pycs": len(per_pyc_changed),
            },
            "per_pyc_changes_sample": {k: per_pyc_changed[k]
                                       for k in sorted(per_pyc_changed)[:12]},
            "note": ("traces_v4 replayed the old 131-pyc corpus against "
                     "universe_v4 (344 rules, pre-rebase anchors).  Rule-level "
                     "coverage diffs are the deliverable; per-pyc true-set diffs "
                     "on shared pycs are diagnostic only -- universe_v6_rebased "
                     "moved anchor lines and v5 adds the legacy_v2 pipeline, so "
                     "per-pyc differences are expected there."),
        }

    summary = {
        "distinct_pyc_runs": runs,
        "distinct_pyc": len(entries_by_pyc),
        "entries": len(records),
        "run_failures": len(run_failures),
        "partial_run_failures": len(partial_failures),
        "partial_run_failures_detail": partial_failures,
        "rules_total": len(rules),
        "rules_hit_true": len(all_true),
        "rules_false_at_site": len(all_false),
        "rules_hit_true_and_false": len(all_true & all_false),
        "empty_cov_true": len(never_true),
        "empty_cov_true_with_located_predicate": len(never_true_located),
        "rules_predicate_not_located": len(not_located),
        "rules_predicate_never_evaluated": sum(
            1 for r in rules if not meas.evaluations.get(r["rule_id"], 0)
            and located.get(r["rule_id"], 0)),
        "predicate_evaluations": sum(meas.evaluations.values()),
        "predicate_evaluations_true": sum(meas.evaluations_true.values()),
        "predicate_evaluations_false": sum(meas.evaluations_false.values()),
        "predicate_evaluation_errors": sum(meas.errors.values()),
        "run_rule_pairs_true": true_pair_total,
        "run_rule_pairs_false": false_pair_total,
        "candidates_located": len(candidates),
        "declared_anchors": len(by_position),
        "anchor_files": anchor_files,
        "parse_errors": parse_errors,
        "unmapped_source_predicates": len(unmapped),
        "run_failures_detail": run_failures,
        "pipelines": list(PIPELINES),
        "resume": {
            "checkpoint": args.checkpoint.replace("\\", "/"),
            "checkpoint_lines": checkpoint_lines,
            "restored_runs": runs - new_runs,
            "new_runs_this_process": new_runs,
            "resumed": bool(state is not None and checkpoint_lines),
            "restart_forced": bool(args.restart),
        },
        "runtime_seconds_pipeline": round(sum(run_timing.values()), 1),
        "elapsed_seconds_this_process": round(time.perf_counter() - started, 1),
    }

    payload = {
        "tool": TRACE_TOOL,
        "version": TOOL_VERSION,
        "note": ("Predicate-aware replay of the 207 v8-chain J pycs through BOTH "
                 "shipped pipelines (region + legacy_v2), matching the per-pyc "
                 "measurement the banked v8 judge run drove (rule_proof_check "
                 "1.4.0, also_legacy=true): a rule is recorded as hit only when "
                 "its predicate (rebuilt from the universe kind+symbol at the "
                 "declared anchor and evaluated on the live frame by "
                 "tools/completeness/rule_proof_check.py) measured TRUE. "
                 "rules_false lists rules measured false at least once. "
                 "NEEDS REVIEW -- this is a measurement, not a G4 verdict."),
        "universe": args.universe.replace("\\", "/"),
        "universe_rules": len(rules),
        "jspace": args.jspace.replace("\\", "/"),
        "inputs": {
            "universe_sha256": file_sha256(args.universe),
            "jspace_sha256": file_sha256(args.jspace),
            "rule_proof_check_sha256": file_sha256(rpc.__file__),
        },
        "pipelines": list(PIPELINES),
        "v8_judge_run_alignment": {
            "note": ("This replay drives the same per-pyc measurement as the "
                     "banked v8 judge run (proof_records_stage3_b1_v8.json): "
                     "also_legacy=true means every pyc runs through region AND "
                     "legacy_v2 inside one begin_run/end_run window, with the "
                     "judge's per-pipeline failure semantics.  Judge-side proof "
                     "options (counting=b1, structural_negative, exemptions) do "
                     "not affect measurement and are echoed as provenance only."),
            "rule_proof_check_version": rpc.TOOL_VERSION,
            "also_legacy": True,
            "counting": "b1",
            "structural_negative": True,
            "structural_negative_exemptions_registered": 7,
            "pipelines": ["region", "legacy_v2"],
        },
        "summary": summary,
        "comparison_with_traces_v4": comparison,
        "records": records,
    }

    write_json(args.out, payload)
    print("[trace_g4_v5] entries=%d runs=%d failed=%d partial=%d "
          "rules_hit_true=%d/%d empty_cov_true=%d"
          % (len(records), runs, len(run_failures), len(partial_failures),
             len(all_true), len(rules), len(never_true)), flush=True)
    if comparison:
        print("[trace_g4_v5] vs traces_v4: rules_hit %d -> %d; empty_cov %d -> %d; "
              "stale_rule_ids=%d stale_entry_ids=%d"
              % (comparison["v4_rules_hit_within_rebased_universe"], len(all_true),
                 comparison["empty_cov_v4_effective"], comparison["empty_cov_v5"],
                 len(comparison["stale_rule_ids_outside_rebased_universe"]),
                 len(comparison["stale_entry_ids_not_in_v8_jspace"])), flush=True)

    # ---- executed code-object inventory (for the triage tiers) ------------ #
    if args.inventory_out:
        inventory = {
            "tool": "g4-executed-inventory",
            "version": TOOL_VERSION,
            "note": ("Which code objects of the universe anchor files actually "
                     "ran, during the import phase and during the 207 J pyc runs "
                     "(region + legacy_v2 pipelines).  Used only to tier rules "
                     "that were never measured true."),
            "anchor_files": anchor_files,
            "phase": {"import": sorted(meas.import_files),
                      "run": sorted(meas.run_files)},
            "files": {f: sorted(({"name": e["name"], "firstlineno": e["firstlineno"],
                                  "phases": sorted(e["phases"])}
                                 for e in v.values()),
                                key=lambda e: (e["name"], e["firstlineno"]))
                      for f, v in sorted(meas.keyed.items())},
        }
        write_json(args.inventory_out, inventory)
        print("[trace_g4_v5] wrote %s (%d anchor files executed)"
              % (args.inventory_out, len(meas.keyed)), flush=True)

    print("[trace_g4_v5] wrote %s" % args.out.replace("\\", "/"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
