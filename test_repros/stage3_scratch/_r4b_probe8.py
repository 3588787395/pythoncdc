# -*- coding: utf-8 -*-
"""R4b probe8: LOAD_CLASSDEREF RULE-b620fe7fb512 flip.

Rule: anchors v2:1121 + v2:3205, pattern
  opname in ('LOAD_NAME','LOAD_GLOBAL','LOAD_FAST','LOAD_DEREF',
             'LOAD_CLOSURE','LOAD_CLASSDEREF')
Guard is hot (t=219 in v8) but member 'LOAD_CLASSDEREF' never observed —
no corpus module contains the opcode. Canonical producer: class body
referencing a free variable of the enclosing function (3.11 emits
LOAD_CLASSDEREF for free vars in class scopes).

Shapes:
  lcd1: minimal  def f(): x=1; class C: y=x
  lcd2: B111-comment shapes: @deco-style via binop/call-arg/f-string in
        class body using the enclosing function's parameter
Modes: --build | default run
"""
import sys, os, json, marshal, struct, collections, hashlib, dis

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(REPO)
sys.path.insert(0, '.')
sys.path.insert(0, 'tools/completeness')

SRC_DIR = 'test_repros/stage3_scratch/_r4b_probe8_src'
PYC_DIR = 'test_repros/stage3_scratch/_r4b_probe8_pyc'

RULES = {
    "RULE-b620fe7fb512": "LOAD_CLASSDEREF",
}

PROBES = {
    'lcd1_minimal': (
        "def lcd1():\n"
        "    x = 1\n"
        "    class C:\n"
        "        y = x\n"
        "    return C\n"),
    'lcd2_rich': (
        "def lcd2(a):\n"
        "    b = a + 2\n"
        "    class D:\n"
        "        u = b + 1\n"
        "        v = max(a, b)\n"
        "        w = f'q{a}:{b}'\n"
        "    return D\n"),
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
        # confirm opcode presence
        found = collections.Counter()
        def walk(code, depth=0):
            found[code.co_name] += sum(
                1 for ins in dis.get_instructions(code)
                if ins.opname == 'LOAD_CLASSDEREF')
            for const in code.co_consts:
                if hasattr(const, 'co_consts'):
                    walk(const, depth + 1)
        walk(c1)
        print('built %-14s LOAD_CLASSDEREF per code obj: %s' % (
            name, dict(found)))


def _load_rpc():
    import rule_proof_check as rpc
    return rpc


def run():
    rpc = _load_rpc()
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
    want = set(RULES)

    from core.cfg import build_cfg
    from core.cfg.region_ast_generator import RegionASTGenerator
    from core.cfg.ast_converter import CFGASTConverter
    from core.cfg.code_generator import CFGCodeGenerator
    from core.cfg.ast_generator_v2 import generate_ast_v2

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
        if len(LOG[rid]) < 120:
            LOG[rid].append('%s:%d@%s subj=%s -> %s' % (
                os.path.basename(meas.current_pyc or '?'), cand.line,
                frame.f_code.co_name, subject[:60], verdict))

    meas._evaluate = logged_evaluate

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

    results = {}
    for pyc in pycs:
        name = os.path.basename(pyc)
        with open(pyc, 'rb') as fh:
            code = marshal.loads(fh.read()[16:])
        outs = {}
        for tag, fn in (('region', _run_region), ('v2', _run_v2)):
            try:
                sys.settrace(meas.global_trace)
                try:
                    meas.current_pyc = pyc
                    out = fn(code)
                finally:
                    sys.settrace(None)
                    meas.current_pyc = None
                outs[tag] = ('OK', out.count('\n') + 1)
            except BaseException as exc:
                outs[tag] = ('EXC:%s' % type(exc).__name__, 0)
        results[name] = outs
        print('%s -> %s' % (name, outs))

    print()
    for rid in want:
        sym = RULES[rid]
        t = meas.evaluations_true.get(rid, 0)
        f = meas.evaluations_false.get(rid, 0)
        print('%s %s: t=%d f=%d' % (rid, sym, t, f))
        trues = [ln for ln in LOG[rid] if ln.endswith('-> TRUE')]
        print('  TRUE evals: %d' % len(trues))
        lcd_trues = [ln for ln in trues if "'LOAD_CLASSDEREF'" in ln]
        print("  TRUE with subj=='LOAD_CLASSDEREF': %d" % len(lcd_trues))
        for ln in lcd_trues[:12]:
            print('   ', ln)
        if not lcd_trues:
            for ln in trues[:8]:
                print('   (other true)', ln)
            for ln in LOG[rid][:10]:
                print('   (log)', ln)


if __name__ == '__main__':
    if '--build' in sys.argv:
        build()
    else:
        run()
