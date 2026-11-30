# -*- coding: utf-8 -*-
"""Instrumented region-pipeline decompile of R3N probe pycs vs control pycs.

Counts sys.settrace line events at the key decision lines of the two
un-reached rule sites to find where the flow diverges:

  rule 5  rag:53656  (_build_boolop_augassign_target 'subscr' check)
           path: ra:34685 merge scan -> rag:55094 gate -> rag:55104 call
                 -> rag:53596 entry -> rag:53656 check
  rule 6  cg:840     (_find_returns_pending_value_successor frame-head check)
           path: rag:72508 claim call -> cg:177 entry -> cg:728/731
                 -> cg:766 entry -> cg:840 check

Targets:  r3n_await_comp, r3n_for_await_comp (rule-6 shapes)
          r3n_attr_augassign (rule-5 shape)
Controls: e09b_g6_async_comps (rule-6 positive), n23_subscr_augassign
          (rule-5 positive)

Run: D:/Python/python.exe -X utf8 test_repros/stage3_scratch/_r3n_trace_probe.py
"""
import ast
import marshal
import os
import sys

REPO = r"F:\Downloads\pythoncdc-main"
OUT = os.path.join(REPO, "test_repros", "stage3_scratch",
                   "_r3n_trace_probe.txt")

TARGETS = [
    ("r3n_await_comp", "test_repros/round13_b1/r3n_await_comp.pyc"),
    ("r3n_for_await_comp", "test_repros/round13_b1/r3n_for_await_comp.pyc"),
    ("r3n_attr_augassign", "test_repros/round13_b1/r3n_attr_augassign.pyc"),
    ("e09b-control", "test_repros/round3/e09b_g6_async_comps.pyc"),
    ("n23g-control", "test_repros/round13_b1/n23_subscr_augassign.pyc"),
]

WATCH = {
    ("region_ast_generator.py", 72508): "rag:72508 comp claim call",
    ("region_ast_generator.py", 55094): "rag:55094 boolop-augassign gate",
    ("region_ast_generator.py", 55104): "rag:55104 augassign-target call",
    ("region_ast_generator.py", 53596): "rag:53596 _build_boolop_augassign_target entry",
    ("region_ast_generator.py", 53656): "rag:53656 'subscr' check",
    ("region_analyzer.py", 34685): "ra:34685 merge scan",
    ("region_analyzer.py", 34690): "ra:34690 STORE_* name kind",
    ("region_analyzer.py", 34694): "ra:34694 STORE_ATTR kind",
    ("region_analyzer.py", 34699): "ra:34699 STORE_SUBSCR kind",
    ("comprehension_generator.py", 177): "cg:177 try_generate_comprehension_assign entry",
    ("comprehension_generator.py", 728): "cg:728 per-comp loop",
    ("comprehension_generator.py", 731): "cg:731 pending-value elif",
    ("comprehension_generator.py", 766): "cg:766 _find_returns_pending_value_successor entry",
    ("comprehension_generator.py", 840): "cg:840 frame-head check",
}
WATCHED_FILES = {f for f, _ in WATCH}


def main():
    os.chdir(REPO)
    sys.path.insert(0, REPO)
    from core.cfg import build_cfg
    from core.cfg.region_ast_generator import RegionASTGenerator
    from core.cfg.ast_converter import CFGASTConverter

    out = open(OUT, "w", encoding="utf-8", newline="\n")
    for label, pyc_rel in TARGETS:
        with open(pyc_rel, "rb") as fh:
            fh.read(16)
            code = marshal.load(fh)

        counts = {}

        def local_tracer(frame, event, arg):
            if event == "line":
                base = frame.f_code.co_filename.replace(
                    "\\", "/").rsplit("/", 1)[-1]
                lbl = WATCH.get((base, frame.f_lineno))
                if lbl:
                    counts[lbl] = counts.get(lbl, 0) + 1
            return local_tracer

        def global_tracer(frame, event, arg):
            if event != "call":
                return None
            base = frame.f_code.co_filename.replace(
                "\\", "/").rsplit("/", 1)[-1]
            if base in WATCHED_FILES:
                return local_tracer
            return None

        err = None
        try:
            sys.settrace(global_tracer)
            try:
                cfg = build_cfg(code)
                gen = RegionASTGenerator(
                    cfg, top_level_code=code if code.co_name == "<module>"
                    else None)
                ast_dict = gen.generate()
                py_ast = CFGASTConverter().convert(ast_dict)
            finally:
                sys.settrace(None)
        except BaseException as exc:
            err = "%s: %s" % (type(exc).__name__, exc)

        out.write("=" * 78 + "\n")
        out.write("%s (%s)\n" % (label, pyc_rel))
        for _, lbl in sorted(WATCH.items(), key=lambda kv: kv[1]):
            n = counts.get(lbl, 0)
            out.write("  %-60s %s\n" % (lbl, n if n else "-"))
        if err:
            out.write("  REGION ERROR: %s\n" % (err,))
        else:
            out.write("  region AST: %s\n"
                      % (ast.dump(py_ast, include_attributes=False)[:1500],))
    out.close()
    print("written:", OUT)


if __name__ == "__main__":
    main()
