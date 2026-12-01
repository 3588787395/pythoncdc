# -*- coding: utf-8 -*-
"""R4b probe9: LOAD_CLASSDEREF routing — can any shape reach the two rule
anchors (v2:1121 _process_instruction LOAD family / v2:3206 _load_instr_to_ast)?

probe8 finding: plain class-body statements (y=x, u=b+1, v=max(a,b),
w=f'..') route through rag's own _sim_wrapping_instr/_build_simple_load
(rag:31944→31922, LOAD_CLASSDEREF handled at rag:31928 — NOT an anchor),
never through the shared ExpressionReconstructor.

Candidate flip shapes (rag paths that call
expr_reconstructor._load_instr_to_ast — the v2:3206 anchor):
  lcd3_chain : class-body chained comparison on closure vars (rag:7387/22131)
  lcd4_attr  : class-body attribute on closure var (rag:71811/71874)
  lcd5_subscr: class-body subscript on closure var (rag:71894)
  lcd6_method: class-body method call on closure var
  lcd7_cmp_attr: class-body compare of attribute of closure var (rag:7387+)
"""
import sys, os, marshal, struct, collections, hashlib

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(REPO)
sys.path.insert(0, '.')
sys.path.insert(0, 'tools/completeness')

SRC_DIR = 'test_repros/stage3_scratch/_r4b_probe9_src'
PYC_DIR = 'test_repros/stage3_scratch/_r4b_probe9_pyc'

PROBES = {
    'lcd3_chain': (
        "def lcd3(a, b, c):\n"
        "    class E:\n"
        "        r = a < b < c\n"
        "    return E\n"),
    'lcd4_attr': (
        "def lcd4(o):\n"
        "    class F:\n"
        "        g = o.attr\n"
        "    return F\n"),
    'lcd5_subscr': (
        "def lcd5(o):\n"
        "    class G:\n"
        "        h = o[1]\n"
        "    return G\n"),
    'lcd6_method': (
        "def lcd6(m):\n"
        "    class K:\n"
        "        p = m.keys()\n"
        "    return K\n"),
    'lcd7_cmp_attr': (
        "def lcd7(o, n):\n"
        "    class L:\n"
        "        r = o.attr == n\n"
        "    return L\n"),
}


def build():
    os.makedirs(SRC_DIR, exist_ok=True)
    os.makedirs(PYC_DIR, exist_ok=True)
    import importlib.util
    magic = importlib.util.MAGIC_NUMBER
    for name, src in PROBES.items():
        c1 = compile(src, name + '.py', 'exec')
        c2 = compile(src, name + '.py', 'exec')
        assert marshal.dumps(c1) == marshal.dumps(c2), name
        blob = magic + struct.pack('<III', 0, 0, len(src)) + marshal.dumps(c1)
        with open(os.path.join(PYC_DIR, name + '.pyc'), 'wb') as fh:
            fh.write(blob)
        with open(os.path.join(SRC_DIR, name + '.py'), 'w', encoding='utf-8') as fh:
            fh.write(src)
        cnt = collections.Counter()
        def walk(code):
            cnt[code.co_name] += sum(
                1 for ins in __import__('dis').get_instructions(code)
                if ins.opname == 'LOAD_CLASSDEREF')
            for const in code.co_consts:
                if hasattr(const, 'co_consts'):
                    walk(const)
        walk(c1)
        print('built %-14s LCD per code obj: %s' % (name, dict(cnt)))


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
    want = {"RULE-b620fe7fb512"}

    LOG = collections.defaultdict(list)
    _orig_evaluate = meas._evaluate

    def logged_evaluate(cand, frame, local_ns):
        if cand.rule_id not in want:
            _orig_evaluate(cand, frame, local_ns)
            return
        rid = cand.rule_id
        pre_t = meas.evaluations_true.get(rid, 0)
        pre_f = meas.evaluations_false.get(rid, 0)
        try:
            subject = repr(eval(cand.subject_compiled, frame.f_globals, local_ns))
        except BaseException as exc:
            subject = 'ERR:%s' % type(exc).__name__
        _orig_evaluate(cand, frame, local_ns)
        d_t = meas.evaluations_true.get(rid, 0) - pre_t
        d_f = meas.evaluations_false.get(rid, 0) - pre_f
        verdict = 'TRUE' if d_t else ('FALSE' if d_f else '?')
        if len(LOG[rid]) < 200:
            LOG[rid].append('%s:%d@%s subj=%s -> %s' % (
                os.path.basename(meas.current_pyc or '?'), cand.line,
                frame.f_code.co_name, subject[:60], verdict))

    meas._evaluate = logged_evaluate

    from core.cfg import build_cfg
    from core.cfg.region_ast_generator import RegionASTGenerator
    from core.cfg import ast_generator_v2 as v2mod
    from core.cfg.ast_converter import CFGASTConverter
    from core.cfg.code_generator import CFGCodeGenerator
    from core.cfg.ast_generator_v2 import generate_ast_v2

    # routing instrumentation
    ROUTE = collections.Counter()
    ROUTE_LOG = collections.defaultdict(list)

    _orig_bsl = RegionASTGenerator._build_simple_load

    def wrapped_bsl(self, instr):
        if instr.opname == 'LOAD_CLASSDEREF':
            ROUTE['rag._build_simple_load'] += 1
            if len(ROUTE_LOG['bsl']) < 30:
                ROUTE_LOG['bsl'].append(
                    '%s@%s ctx=%s' % (os.path.basename(getattr(meas, 'current_pyc', '') or '?'),
                                      frame_name(), instr.argval))
        return _orig_bsl(self, instr)

    RegionASTGenerator._build_simple_load = wrapped_bsl

    _orig_lita = v2mod.ExpressionReconstructor._load_instr_to_ast

    def wrapped_lita(self, instr):
        if instr.opname == 'LOAD_CLASSDEREF':
            ROUTE['v2._load_instr_to_ast(3206 anchor)'] += 1
            if len(ROUTE_LOG['lita']) < 30:
                ROUTE_LOG['lita'].append(
                    '%s@%s argval=%s' % (os.path.basename(getattr(meas, 'current_pyc', '') or '?'),
                                         frame_name(), instr.argval))
        return _orig_lita(self, instr)

    v2mod.ExpressionReconstructor._load_instr_to_ast = wrapped_lita

    _orig_pi = v2mod.ExpressionReconstructor._process_instruction

    def wrapped_pi(self, instr):
        if instr.opname == 'LOAD_CLASSDEREF':
            ROUTE['v2._process_instruction(1121 anchor)'] += 1
            if len(ROUTE_LOG['pi']) < 30:
                ROUTE_LOG['pi'].append(
                    '%s@%s argval=%s' % (os.path.basename(getattr(meas, 'current_pyc', '') or '?'),
                                         frame_name(), instr.argval))
        return _orig_pi(self, instr)

    v2mod.ExpressionReconstructor._process_instruction = wrapped_pi

    def frame_name():
        f = sys._getframe(3)
        return f.f_code.co_name

    def _run_region(code):
        gen = RegionASTGenerator(build_cfg(code))
        astree = gen.generate()
        node = CFGASTConverter().convert(astree)
        return CFGCodeGenerator().generate(node)

    def _run_v2(code):
        astree = generate_ast_v2(build_cfg(code))
        node = CFGASTConverter().convert(astree)
        return CFGCodeGenerator().generate(node)

    pycs = sorted(os.path.join(PYC_DIR, f) for f in os.listdir(PYC_DIR)
                  if f.endswith('.pyc'))

    for pyc in pycs:
        name = os.path.basename(pyc)
        with open(pyc, 'rb') as fh:
            code = marshal.loads(fh.read()[16:])
        for tag, fn in (('region', _run_region), ('v2', _run_v2)):
            try:
                sys.settrace(meas.global_trace)
                try:
                    meas.current_pyc = pyc
                    src = fn(code)
                finally:
                    sys.settrace(None)
                    meas.current_pyc = None
                print('=== %s [%s] ===' % (name, tag))
                print(src.rstrip())
            except BaseException as exc:
                print('=== %s [%s] EXC %r' % (name, tag, exc))
        print()

    rid = "RULE-b620fe7fb512"
    print('%s: t=%d f=%d' % (rid, meas.evaluations_true.get(rid, 0),
                             meas.evaluations_false.get(rid, 0)))
    lcd_trues = [ln for ln in LOG[rid]
                 if ln.endswith('-> TRUE') and "'LOAD_CLASSDEREF'" in ln]
    print('anchor evals with LOAD_CLASSDEREF TRUE: %d' % len(lcd_trues))
    for ln in lcd_trues[:20]:
        print('   ', ln)
    if not lcd_trues:
        trues = [ln for ln in LOG[rid] if ln.endswith('-> TRUE')]
        print('  (all anchor TRUE evals: %d; distinct subj: %s)' % (
            len(trues),
            sorted({ln.split('subj=')[1].split(' ->')[0] for ln in trues})))
    print()
    print('ROUTING:', dict(ROUTE))
    for k, v in ROUTE_LOG.items():
        print('  route %s: %s' % (k, v[:10]))


if __name__ == '__main__':
    if '--build' in sys.argv:
        build()
    else:
        run()
