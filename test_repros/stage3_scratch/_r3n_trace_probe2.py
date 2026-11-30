# -*- coding: utf-8 -*-
"""Line-event histogram diff: R3N probe shapes vs their controls.

Runs the exact region-pipeline invocation used by rule_proof_check.py
(build_cfg -> RegionASTGenerator -> generate -> CFGASTConverter) under
sys.settrace, recording a (file, lineno) -> count histogram for the three
region-pipeline files.  Then prints, per pair (target vs control):

  - lines hit by CONTROL but not by TARGET (the divergence candidates)
  - lines hit by TARGET but not by CONTROL

Pairs:
  rule 6: r3n_await_comp  vs e09b_g6_async_comps   (cg:840 site)
  rule 5: r3n_attr_augassign vs n23_subscr_augassign (rag:53656 site)

Run: D:/Python/python.exe -X utf8 test_repros/stage3_scratch/_r3n_trace_probe2.py
"""
import marshal
import os
import sys
from collections import defaultdict

REPO = r"F:\Downloads\pythoncdc-main"
OUT = os.path.join(REPO, "test_repros", "stage3_scratch",
                   "_r3n_trace_probe2.txt")

WATCHED = ("comprehension_generator.py", "region_ast_generator.py",
           "region_analyzer.py")

PAIRS = [
    ("rule6", "test_repros/round13_b1/r3n_await_comp.pyc",
     "test_repros/round3/e09b_g6_async_comps.pyc"),
    ("rule5", "test_repros/round13_b1/r3n_attr_augassign.pyc",
     "test_repros/round13_b1/n23_subscr_augassign.pyc"),
]


def run_region(pyc_rel):
    os.chdir(REPO)
    sys.path.insert(0, REPO)
    from core.cfg import build_cfg
    from core.cfg.region_ast_generator import RegionASTGenerator
    from core.cfg.ast_converter import CFGASTConverter

    hist = defaultdict(lambda: defaultdict(int))  # file -> lineno -> count

    def local_tracer(frame, event, arg):
        if event == "line":
            base = frame.f_code.co_filename.replace(
                "\\", "/").rsplit("/", 1)[-1]
            if base in WATCHED:
                hist[base][frame.f_lineno] += 1
        return local_tracer

    def global_tracer(frame, event, arg):
        if event != "call":
            return None
        base = frame.f_code.co_filename.replace(
            "\\", "/").rsplit("/", 1)[-1]
        if base in WATCHED:
            return local_tracer
        return None

    with open(pyc_rel, "rb") as fh:
        fh.read(16)
        code = marshal.load(fh)
    err = None
    try:
        sys.settrace(global_tracer)
        try:
            cfg = build_cfg(code)
            gen = RegionASTGenerator(
                cfg, top_level_code=code if code.co_name == "<module>"
                else None)
            ast_dict = gen.generate()
            CFGASTConverter().convert(ast_dict)
        finally:
            sys.settrace(None)
    except BaseException as exc:
        err = "%s: %s" % (type(exc).__name__, exc)
    return hist, err


def fmt_lines(h):
    return " ".join("%d:%d" % (ln, n) for ln, n in sorted(h.items()))


def main():
    out = open(OUT, "w", encoding="utf-8", newline="\n")
    for label, tgt_pyc, ctl_pyc in PAIRS:
        tgt, tgt_err = run_region(tgt_pyc)
        ctl, ctl_err = run_region(ctl_pyc)
        out.write("=" * 78 + "\n")
        out.write("%s\n  target : %s%s\n  control: %s%s\n"
                  % (label, tgt_pyc,
                     ("  ERR=" + tgt_err) if tgt_err else "",
                     ctl_pyc,
                     ("  ERR=" + ctl_err) if ctl_err else ""))
        for f in WATCHED:
            t, c = tgt.get(f, {}), ctl.get(f, {})
            only_ctl = sorted(set(c) - set(t))
            only_tgt = sorted(set(t) - set(c))
            out.write("  [%s] target_lines=%d control_lines=%d\n"
                      % (f, len(t), len(c)))
            out.write("    hit by CONTROL only (target missed):\n")
            for ln in only_ctl:
                out.write("      %5d  x%d\n" % (ln, c[ln]))
            out.write("    hit by TARGET only:\n")
            for ln in only_tgt:
                out.write("      %5d  x%d\n" % (ln, t[ln]))
            # compact full histogram of the target (small modules)
            out.write("    target histogram: %s\n" % fmt_lines(t))
    out.close()
    print("written:", OUT)


if __name__ == "__main__":
    main()
