# -*- coding: utf-8 -*-
"""Build and trace R3N rule-6 candidate shapes (false-only at cg:840).

For each candidate module:
  1. write test_repros/round13_b1/<name>.py and its pyc (3.11.7 discipline)
  2. run the exact REGION pipeline (build_cfg -> RegionASTGenerator ->
     generate) under sys.settrace, counting key claim/chain lines:
       rag:72508 comp claim; cg:178 call; cg:188 comp found; cg:281 per-comp
       loop; cg:655 else-chain; cg:662 RETURN-end check; cg:684 elif;
       cg:723 _ret_succ found; cg:728/731 pending-value elif; cg:840 the
       rule-6 predicate; cg:841 frame-head skip; cg:846 RETURN_VALUE-tail
  3. at every cg:840 line event, capture s_instrs[0].opname from frame
     locals and evaluate membership in _frame_heads (the exact predicate)
Report which candidates evaluate cg:840 and whether every eval is FALSE.

Run: D:/Python/python.exe -X utf8 test_repros/stage3_scratch/_r3n_cand_test.py
"""
import marshal
import os
import struct
import sys

REPO = r"F:\Downloads\pythoncdc-main"
OUT = os.path.join(REPO, "test_repros", "stage3_scratch",
                   "_r3n_cand_report.txt")
MAGIC = b"\xa7\x0d\x0d\x0a"

HELP = '''

async def r3n_g(x):
    return x
'''

CANDS = [
    ("r3n_asyncfor_awaitret", '''async def r3n_asyncfor_awaitret(ait, xs):
    async for i in ait():
        if i:
            return [await r3n_g(x) for x in xs if x]
    return []
''' + HELP),
    ("r3n_asyncfor_awaitarg", '''async def r3n_asyncfor_awaitarg(ait, d):
    acc = []
    async for i in ait():
        if i:
            acc.extend({k: await r3n_g(v) for k, v in d.items() if v})
    return acc
''' + HELP),
    ("r3n_asyncfor_awaitstore", '''async def r3n_asyncfor_awaitstore(ait, xs):
    ys = []
    async for i in ait():
        if i:
            ys = [await r3n_g(x) for x in xs]
    return ys
''' + HELP),
    ("r3n_asyncfor_asynccompret", '''async def r3n_asyncfor_asynccompret(ait):
    async for i in ait():
        if i:
            return [x async for x in ait()]
    return []
''' + HELP),
    ("r3n_asyncfor_compstore", '''async def r3n_asyncfor_compstore(ait, xs):
    acc = []
    async for i in ait():
        if i:
            acc = [x for x in xs]
    return acc
''' + HELP),
    ("r3n_asyncforbody_awaitstore", '''async def r3n_asyncforbody_awaitstore(ait, xs):
    ys = None
    async for i in ait():
        ys = [await r3n_g(x) for x in xs]
    return ys
''' + HELP),
    ("r3n_afterloop_awaitstore", '''async def r3n_afterloop_awaitstore(ait, xs):
    async for i in ait():
        pass
    ys = [await r3n_g(x) for x in xs]
    return ys
''' + HELP),
    ("r3n_if_asynccompret", '''async def r3n_if_asynccompret(flag, ait):
    if flag:
        return [x async for x in ait()]
    return []
''' + HELP),
]

CONTROLS = [
    ("e09b", "test_repros/round3/e09b_g6_async_comps.pyc"),
    ("n23", "test_repros/round13_b1/n23_subscr_augassign.pyc"),
]

WATCH_RAG = {72508}
WATCH_CG = {178, 188, 281, 655, 662, 684, 723, 728, 731, 840, 841, 846,
            849, 871}


def build_pyc(name, src):
    py_rel = "test_repros/round13_b1/%s.py" % name
    py_abs = os.path.join(REPO, "test_repros", "round13_b1",
                          "%s.py" % name)
    with open(py_abs, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(src)
    src_bytes = src.encode("utf-8")
    code = compile(src, py_rel.replace("/", "\\"), "exec",
                   dont_inherit=True)
    pyc_abs = os.path.join(REPO, "test_repros", "round13_b1",
                           "%s.pyc" % name)
    with open(pyc_abs, "wb") as fh:
        fh.write(MAGIC + struct.pack("<III", 0, 0, len(src_bytes))
                 + marshal.dumps(code))
    return code


def trace_region(code, out):
    os.chdir(REPO)
    sys.path.insert(0, REPO)
    from core.cfg import build_cfg
    from core.cfg.region_ast_generator import RegionASTGenerator

    counts = {}
    evals = []

    def local_tracer(frame, event, arg):
        base = frame.f_code.co_filename.replace(
            "\\", "/").rsplit("/", 1)[-1]
        if event == "line":
            if base == "region_ast_generator.py":
                if frame.f_lineno in WATCH_RAG:
                    k = "rag:%d" % frame.f_lineno
                    counts[k] = counts.get(k, 0) + 1
            elif base == "comprehension_generator.py":
                ln = frame.f_lineno
                if ln in WATCH_CG:
                    k = "cg:%d" % ln
                    counts[k] = counts.get(k, 0) + 1
                if ln == 840:
                    loc = frame.f_locals
                    instrs = loc.get("s_instrs")
                    heads = loc.get("_frame_heads")
                    if instrs and heads is not None:
                        op = instrs[0].opname
                        evals.append((op, op in heads))
        return local_tracer

    def global_tracer(frame, event, arg):
        if event != "call":
            return None
        base = frame.f_code.co_filename.replace(
            "\\", "/").rsplit("/", 1)[-1]
        if base in ("region_ast_generator.py",
                    "comprehension_generator.py"):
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
            gen.generate()
        finally:
            sys.settrace(None)
    except BaseException as exc:
        err = "%s: %s" % (type(exc).__name__, exc)
    out.write("  ERR=%s\n" % err)
    for k in sorted(counts):
        out.write("    %-10s x%d\n" % (k, counts[k]))
    n_true = sum(1 for _, r in evals if r)
    n_false = sum(1 for _, r in evals if not r)
    out.write("    cg:840 evals: %d (true=%d false=%d)\n"
              % (len(evals), n_true, n_false))
    for op, res in evals:
        out.write("      observed=%s predicate=%s\n"
                  % (op, "TRUE" if res else "FALSE"))
    return n_true, n_false


def load_pyc(pyc_rel):
    with open(os.path.join(REPO, pyc_rel), "rb") as fh:
        fh.read(16)
        return marshal.load(fh)


def main():
    out = open(OUT, "w", encoding="utf-8", newline="\n")
    for name, src in CANDS:
        code = build_pyc(name, src)
        out.write("%s\n%s\n" % ("=" * 74, name))
        n_true, n_false = trace_region(code, out)
        if evals_verdict(n_true, n_false):
            out.write("  VERDICT: FALSE-ONLY at cg:840\n")
        elif n_false == 0 and n_true == 0:
            out.write("  VERDICT: cg:840 never evaluated\n")
        else:
            out.write("  VERDICT: has TRUE evals (unusable)\n")
    for name, pyc_rel in CONTROLS:
        code = load_pyc(pyc_rel)
        out.write("%s\n%s (control)\n" % ("=" * 74, name))
        trace_region(code, out)
    out.close()
    print("written:", OUT)


def evals_verdict(n_true, n_false):
    return n_true == 0 and n_false > 0


if __name__ == "__main__":
    main()
