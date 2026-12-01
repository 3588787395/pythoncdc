# -*- coding: utf-8 -*-
"""R4b probe11: can a region run observe LOAD_CLASSDEREF at the anchors
BEFORE the rule resolves (first TRUE+FALSE pair)?

probe10 facts:
- region runs resolve the rule at the class statement setup's LOAD_CLOSURE
  (linear reconstruction of [LOAD_BUILD_CLASS, PUSH_NULL, LOAD_CLOSURE, ...]).
- isolated v2 runs are clean (first anchor events ARE the LCD evals,
  t=0 f=0, projection_true=3) — but the official driver runs region first
  in the same per-pyc run, so v2's evals get skipped post-resolution.

probe11 candidates:
- w1: class inside `with 1:` (WithRegion entry-block processing skips
      class-def instruction sequences per rag:1653-1670; `with 1:` uses
      LOAD_CONST so no guard eval from the context expression).
- w2: same but chain-compare in the class body (3206 path).
- w3: control — plain class (expected: resolve at setup LOAD_CLOSURE).

Instrumentation: all RID evals (with pre/post resolution state), all
LOAD_CLASSDEREF anchor entries, and _build_store_statement calls for
dunder targets (__module__/__qualname__) or LCD-bearing instrs — to see
whether the nested class-body generator evaluates the dunder stores'
LOAD_NAME (a guard-TRUE that would resolve before the LCD statement).
"""
import sys, os, marshal, struct, collections

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(REPO)
sys.path.insert(0, '.')
sys.path.insert(0, 'tools/completeness')

RID = "RULE-b620fe7fb512"

SOURCES = {
    'w1_with_const': "def f():\n    w = 5\n    with 1:\n        class C:\n            y = w\n    return C\n",
    'w2_with_chain': "def f():\n    w = 5\n    with 1:\n        class C:\n            r = w < w < w\n    return C\n",
    'w3_plain': "def f():\n    w = 5\n    class C:\n        y = w\n    return C\n",
}


def build_pycs():
    import importlib.util
    d = os.path.join('test_repros', 'stage3_scratch', '_r4b_probe11_pyc')
    os.makedirs(d, exist_ok=True)
    magic = importlib.util.MAGIC_NUMBER
    for name, src in SOURCES.items():
        code = compile(src, '<%s>' % name, 'exec')
        path = os.path.join(d, name + '.pyc')
        with open(path, 'wb') as fh:
            fh.write(magic + struct.pack('<III', 0, 0, len(src)) + marshal.dumps(code))
        print('built', path)


def run():
    import rule_proof_check as rpc
    UNIVERSE = rpc.load('.trae/specs/achieve-any-syntax-completeness/rounds/round13/rows/universe_v6_rebased.json')
    _by_key, by_position = rpc.build_rule_index(UNIVERSE)
    anchor_files = sorted({f for (f, _l, _k, _s) in by_position})
    candidates = []
    unmapped = []
    for path in anchor_files:
        try:
            rpc._scan_file(path, by_position, candidates, unmapped)
        except BaseException as exc:
            print('parse error %s: %s' % (path, exc))
    candidates_by_line = collections.defaultdict(list)
    for cand in candidates:
        candidates_by_line[(cand.file, cand.line)].append(cand)
    meas = rpc.Measurer(candidates_by_line, candidates)
    want = {RID}

    EVENTS = []
    _orig_evaluate = meas._evaluate

    def logged_evaluate(cand, frame, local_ns):
        if cand.rule_id not in want:
            _orig_evaluate(cand, frame, local_ns)
            return
        try:
            subject = repr(eval(cand.subject_compiled, frame.f_globals, local_ns))
        except BaseException as exc:
            subject = 'ERR:%s' % type(exc).__name__
        pre_t = meas.run_true.get(RID, 0)
        pre_f = meas.run_false.get(RID, 0)
        pre_resolved = RID in meas.run_resolved
        _orig_evaluate(cand, frame, local_ns)
        d_t = meas.run_true.get(RID, 0) - pre_t
        d_f = meas.run_false.get(RID, 0) - pre_f
        verdict = 'TRUE' if d_t else ('FALSE' if d_f else '?')
        EVENTS.append('eval line=%d subj=%s -> %s (pre_resolved=%s pre_t=%d pre_f=%d now_resolved=%s)' % (
            cand.line, subject[:30], verdict, pre_resolved, pre_t, pre_f,
            RID in meas.run_resolved))

    meas._evaluate = logged_evaluate

    from core.cfg import build_cfg
    from core.cfg.region_ast_generator import RegionASTGenerator
    from core.cfg import ast_generator_v2 as v2mod
    from core.cfg.ast_converter import CFGASTConverter
    from core.cfg.code_generator import CFGCodeGenerator
    from core.cfg.ast_generator_v2 import generate_ast_v2

    _orig_pi = v2mod.ExpressionReconstructor._process_instruction
    _orig_lita = v2mod.ExpressionReconstructor._load_instr_to_ast
    _orig_bss = RegionASTGenerator._build_store_statement

    def wrapped_pi(self, instr):
        if instr.opname == 'LOAD_CLASSDEREF':
            EVENTS.append('LCD->_process_instruction caller=%s (resolved=%s t=%d f=%d)' % (
                sys._getframe(2).f_code.co_name, RID in meas.run_resolved,
                meas.run_true.get(RID, 0), meas.run_false.get(RID, 0)))
        return _orig_pi(self, instr)

    def wrapped_lita(self, instr):
        if instr.opname == 'LOAD_CLASSDEREF':
            EVENTS.append('LCD->_load_instr_to_ast caller=%s (resolved=%s t=%d f=%d)' % (
                sys._getframe(2).f_code.co_name, RID in meas.run_resolved,
                meas.run_true.get(RID, 0), meas.run_false.get(RID, 0)))
        return _orig_lita(self, instr)

    def wrapped_bss(self, instrs, block=None, **kw):
        try:
            target = None
            ops = [i.opname for i in instrs]
            for i in instrs:
                if i.opname.startswith('STORE_'):
                    target = str(i.argval)
                    break
            interesting = (target in ('__module__', '__qualname__')
                           or 'LOAD_CLASSDEREF' in ops
                           or 'LOAD_BUILD_CLASS' in ops)
            if interesting:
                EVENTS.append('store_stmt target=%s ops=%s (resolved=%s t=%d f=%d)' % (
                    target, ops[:8], RID in meas.run_resolved,
                    meas.run_true.get(RID, 0), meas.run_false.get(RID, 0)))
        except BaseException:
            pass
        return _orig_bss(self, instrs, block=block, **kw)

    v2mod.ExpressionReconstructor._process_instruction = wrapped_pi
    v2mod.ExpressionReconstructor._load_instr_to_ast = wrapped_lita
    RegionASTGenerator._build_store_statement = wrapped_bss

    def _run_region(code):
        gen = RegionASTGenerator(build_cfg(code))
        astree = gen.generate()
        node = CFGASTConverter().convert(astree)
        return CFGCodeGenerator().generate(node)

    def _run_v2(code):
        astree = generate_ast_v2(build_cfg(code))
        node = CFGASTConverter().convert(astree)
        return CFGCodeGenerator().generate(node)

    d = os.path.join('test_repros', 'stage3_scratch', '_r4b_probe11_pyc')
    for fname in sorted(os.listdir(d)):
        if not fname.endswith('.pyc'):
            continue
        with open(os.path.join(d, fname), 'rb') as fh:
            code = marshal.loads(fh.read()[16:])
        for tag, fn in (('region', _run_region), ('v2', _run_v2)):
            EVENTS.append('--- RUN %s [%s] ---' % (fname, tag))
            meas.begin_run(fname)
            try:
                sys.settrace(meas.global_trace)
                try:
                    out = fn(code)
                finally:
                    sys.settrace(None)
            except BaseException as exc:
                EVENTS.append('EXC %s: %s' % (type(exc).__name__, exc))
            meas.end_run()
            proj = meas.projection_true.get(RID, 0)
            lcd_unresolved = sum(1 for e in EVENTS
                                 if e.startswith('LCD->') and 'resolved=False' in e)
            print('%s [%s]: proj_true=%d lcd_unresolved=%d out=%r' % (
                fname, tag, proj, lcd_unresolved,
                (out or '')[:60].replace('\n', '; ')))
            for e in EVENTS[1:]:
                print('   ', e)
            EVENTS = []


if __name__ == '__main__':
    if '--build' in sys.argv:
        build_pycs()
    else:
        run()
