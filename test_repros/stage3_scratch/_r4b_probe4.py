# -*- coding: utf-8 -*-
"""R4b probe batch 4.

Series (each targets one open rule, mechanism-informed):
  w5-w9   _pre_store_ops 59341  — with ctx as f: + bare await/yield split +
                                 walrus-on-target in ternary cond of call
  u8-u11  UNARY_INVERT 60495    — invert in PRECEDING stmt, ternary after
  t8-t11  _TRUE_POLARITY 56597  — value-diamond Return(IfExp) with `not`-folded
                                 TRUE-polarity cond jump (teardown/bare/exc)
  b12-b15 _b68_machinery 5498   — machinery op in scanned trailing block
  yf4-yf8 YieldFrom 2981/4742   — yield-from raw-dict channels
  it1-it3 Iter 2775 (control)   — v2 Iter produce->consume chain
  g1      GenExpr (control)     — genexpr shapes (no producer => FALSE)
  l1      <lambda> (control)    — lambda name shapes (identifier => FALSE)
  sa1     SETUP_ANNOTATIONS ctl — module/class annotations (58932 already TRUE)
Modes: --build | --channel (dict-arrival diagnostic) | default run
"""
import sys, os, json, marshal, struct, collections, hashlib

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(REPO)
sys.path.insert(0, '.')
sys.path.insert(0, 'tools/completeness')

SRC_DIR = 'test_repros/stage3_scratch/_r4b_probe4_src'
PYC_DIR = 'test_repros/stage3_scratch/_r4b_probe4_pyc'

RULES = {
    "RULE-4773744d80c4": "<lambda>",
    "RULE-d46e58a97d98": "Iter",
    "RULE-bed4750b6923": "SETUP_ANNOTATIONS",
    "RULE-1dc9e2f98754": "Slice",
    "RULE-097f2c50ba6b": "UNARY_INVERT",
    "RULE-0453cb2cf048": "YieldFrom",
    "RULE-938087af729e": "__NESTED_FUNC__",
    "RULE-4743f0da62f0": "_b113_stop_ops",
    "RULE-e4932ccfc508": "_b68_machinery",
    "RULE-aca0cb9d01d5": "_kop_names",
    "RULE-d0e49b29cc07": "_TRUE_POLARITY",
    "RULE-1ebd3fdc3786": "_pre_store_ops",
}

PROBES = {
    # ---- w-series: 59341 _pre_store flip shape (with+await split+walrus-on-target)
    'w5_pre_store': (
        "async def w5(ctx, h, sink, b, c):\n"
        "    with ctx as f:\n"
        "        await h()\n"
        "        return sink((f := 1), b if c else 0)\n"),
    'w6_pre_store': (
        "async def w6(ctx, h, sink, b, c):\n"
        "    async with ctx as f:\n"
        "        await h()\n"
        "        return sink((f := 1), b if c else 0)\n"),
    'w7_pre_store': (
        "def w7(ctx, g, sink, b, c):\n"
        "    with ctx as f:\n"
        "        yield from g()\n"
        "        return sink((f := 1), b if c else 0)\n"),
    'w8_pre_store_ctl': (  # no walrus -> expect FALSE evals (guard runs)
        "async def w8(ctx, h, sink, b, c):\n"
        "    with ctx as f:\n"
        "        await h()\n"
        "        return sink(1, b if c else 0)\n"),
    'w9_pre_store_ctl': (  # walrus on different name 'n' -> expect no TRUE
        "async def w9(ctx, h, sink, b, c):\n"
        "    with ctx as f:\n"
        "        await h()\n"
        "        return sink((n := 1), b if c else 0)\n"),
    # ---- u-series: 60495 preload-range invert (preceding statement)
    'u8_invert': (
        "def u8(x, a, b, c):\n"
        "    y = ~x\n"
        "    z = a if b else c\n"
        "    return y + z\n"),
    'u9_invert': (
        "def u9(d, a, b, c):\n"
        "    q = ~len(d)\n"
        "    x = y = a if b else c\n"
        "    return q + x + y\n"),
    'u10_invert': (
        "def u10(t, a, b, c):\n"
        "    q = ~t\n"
        "    v = 0\n"
        "    v += a if b else c\n"
        "    return q + v\n"),
    'u11_invert': (
        "def u11(x, a, b, c):\n"
        "    q = ~x\n"
        "    return len(a if b else c) + q\n"),
    # ---- t-series: 56597 TRUE-polarity value diamond (not-folded cond)
    't8_truepol': (
        "def t8(a):\n"
        "    for i in range(3):\n"
        "        if i == 1:\n"
        "            return 2 if not a else 1\n"
        "    return 0\n"),
    't9_truepol': (
        "def t9(a):\n"
        "    return 2 if not a else 1\n"),
    't10_truepol': (
        "def t10(a, b):\n"
        "    for i in range(3):\n"
        "        if i:\n"
        "            return 2 if not (a and b) else 1\n"
        "    return 0\n"),
    't11_truepol': (
        "def t11(a):\n"
        "    try:\n"
        "        y = int('1')\n"
        "    except ValueError:\n"
        "        return 2 if not a else 1\n"
        "    return y\n"),
    # ---- b-series: 5498 machinery op in scanned trailing block
    'b12_b68': (
        "def b12(v, a):\n"
        "    try:\n"
        "        x = a\n"
        "    except Exception as e:\n"
        "        if v:\n"
        "            y = str(e)\n"
        "        else:\n"
        "            y = 'q'\n"
        "        z = y.upper()\n"
        "    finally:\n"
        "        pass\n"
        "    return z\n"),
    'b13_b68': (
        "def b13(ctx):\n"
        "    try:\n"
        "        with ctx:\n"
        "            x = 1\n"
        "    finally:\n"
        "        pass\n"
        "    return x\n"),
    'b14_b68': (
        "def b14(v):\n"
        "    try:\n"
        "        try:\n"
        "            x = int(v)\n"
        "        except ValueError:\n"
        "            x = 0\n"
        "        y = x\n"
        "    finally:\n"
        "        pass\n"
        "    return y\n"),
    'b15_b68': (
        "def b15(v, a):\n"
        "    try:\n"
        "        x = a\n"
        "    except Exception as e:\n"
        "        for i in range(2):\n"
        "            y = str(e) + str(i)\n"
        "    finally:\n"
        "        pass\n"
        "    return x\n"),
    'b5c_b68_ctl': (  # b5 replica: scanned guard blocks, no machinery -> FALSE
        "def b5c(rows):\n"
        "    out = []\n"
        "    for r in rows:\n"
        "        try:\n"
        "            if r < 0:\n"
        "                raise ValueError(r)\n"
        "        finally:\n"
        "            if r < 0:\n"
        "                continue\n"
        "        out.append(r)\n"
        "    return out\n"),
    # ---- yf-series: YieldFrom raw-dict channels
    'yf4_yieldfrom': (
        "def yf4(g, h):\n"
        "    return g((yield from h()))\n"),
    'yf5_yieldfrom': (
        "def yf5(g):\n"
        "    x = yield from g()\n"
        "    return x\n"),
    'yf6_yieldfrom': (
        "def yf6(g):\n"
        "    yield from g()\n"),
    'yf7_yieldfrom': (
        "def yf7(g):\n"
        "    r = f'result: {(yield from g())}'\n"
        "    yield r\n"),
    'yf8_yieldfrom': (
        "def yf8(g):\n"
        "    r = (yield from g()) + 1\n"
        "    return r\n"),
    # ---- it-series: Iter control (v2 produce -> converter consume)
    'it1_iter_ctl': (
        "def it1(x):\n"
        "    return [i for i in x]\n"
        "def it2(x):\n"
        "    return {i: i for i in x}\n"
        "def it3(x):\n"
        "    return list(i for i in x)\n"),
    # ---- g1: GenExpr control (all genexpr shapes -> expect FALSE, no producer)
    'g1_genexpr_ctl': (
        "def g1a(x):\n"
        "    return list(i * 2 for i in x)\n"
        "def g1b(x):\n"
        "    return sum(1 for i in x if i)\n"
        "def g1c(x):\n"
        "    return {i for i in x}\n"),
    # ---- l1: <lambda> control (name shapes -> expect FALSE)
    'l1_lambda_ctl': (
        "f1 = lambda a: a + 1\n"
        "def l1b(x):\n"
        "    g = lambda: lambda y: y * x\n"
        "    return g()(3)\n"),
    # ---- sa1: SETUP_ANNOTATIONS control (58932 already known TRUE)
    'sa1_setupann_ctl': (
        "sa_x: int = 1\n"
        "def sa1f(p: str = 'q') -> int:\n"
        "    sa_y: int = len(p)\n"
        "    return sa_y\n"
        "class sa1c:\n"
        "    sa_z: int = 2\n"),
}


def build():
    os.makedirs(SRC_DIR, exist_ok=True)
    os.makedirs(PYC_DIR, exist_ok=True)
    for name, src in PROBES.items():
        src_path = os.path.join(SRC_DIR, name + '.py')
        pyc_path = os.path.join(PYC_DIR, name + '.pyc')
        with open(src_path, 'w', encoding='utf-8') as fh:
            fh.write(src)
        c1 = compile(src, name + '.py', 'exec')
        c2 = compile(src, name + '.py', 'exec')
        assert marshal.dumps(c1) == marshal.dumps(c2), name
        blob = (importlib_magic() + struct.pack('<III', 0, 0, len(src.encode('utf-8')))
                + marshal.dumps(c1))
        with open(pyc_path, 'wb') as fh:
            fh.write(blob)
        print('built %s sha16=%s' % (name, hashlib.sha256(blob).hexdigest()[:16]))


def importlib_magic():
    import importlib.util
    return importlib.util.MAGIC_NUMBER


def _load_rpc():
    import rule_proof_check as rpc
    return rpc


def _make_measurer(rpc, want):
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
    return meas, want


def run_channel():
    """Dict-arrival diagnostic: which raw dicts reach _generate_expression
    and from which caller — run on probe3 pycs (contains the PROVEN s2 Slice
    flip) plus n19 (70 YieldFrom evals)."""
    rpc = _load_rpc()
    meas, want = _make_measurer(rpc, set(RULES))
    from core.cfg import build_cfg
    from core.cfg.region_ast_generator import RegionASTGenerator
    from core.cfg.ast_converter import CFGASTConverter
    from core.cfg.code_generator import CFGCodeGenerator
    from core.cfg.ast_generator_v2 import generate_ast_v2

    CHAN = []
    _orig_ge = CFGCodeGenerator._generate_expression

    def ge_wrapper(self, node, parent_precedence=0, *a, **kw):
        if isinstance(node, dict) and len(CHAN) < 400:
            fr = sys._getframe(1)
            CHAN.append('GE-dict %s type=%-14s caller=%s:%d pyc=%s' % (
                '', str(node.get('type'))[:14], fr.f_code.co_name,
                fr.f_lineno, os.path.basename(getattr(meas, 'current_pyc', '') or '?')))
        return _orig_ge(self, node, parent_precedence, *a, **kw)

    CFGCodeGenerator._generate_expression = ge_wrapper

    _orig_gdep = CFGCodeGenerator._get_dict_expr_precedence

    def gdep_wrapper(self, node):
        if isinstance(node, dict) and len(CHAN) < 400:
            fr = sys._getframe(1)
            CHAN.append('GDEP-dict type=%-14s caller=%s:%d pyc=%s' % (
                str(node.get('type'))[:14], fr.f_code.co_name,
                fr.f_lineno, os.path.basename(getattr(meas, 'current_pyc', '') or '?')))
        return _orig_gdep(self, node)

    CFGCodeGenerator._get_dict_expr_precedence = gdep_wrapper

    targets = []
    p3dir = 'test_repros/stage3_scratch/_r4b_probe3_pyc'
    if os.path.isdir(p3dir):
        targets += [os.path.join(p3dir, f) for f in sorted(os.listdir(p3dir))
                    if f.endswith('.pyc') and ('slice' in f or 'yield' in f)]
    n19 = 'test_repros/round13_b1/n19_spec_battery.pyc'
    if os.path.exists(n19):
        targets.append(n19)

    for pyc in targets:
        print('--- channel', os.path.basename(pyc))
        with open(pyc, 'rb') as fh:
            fh.read(16)
            code = marshal.load(fh)
        meas.begin_run(pyc)
        for tag, fn in (('region', _run_region), ('v2', _run_v2)):
            try:
                sys.settrace(meas.global_trace)
                try:
                    fn(code, RegionASTGenerator, CFGASTConverter,
                       CFGCodeGenerator, generate_ast_v2, build_cfg)
                finally:
                    sys.settrace(None)
            except BaseException as exc:
                print('  %s fail: %s: %s' % (tag, type(exc).__name__, exc))
        meas.end_run()

    print()
    print('CHANNEL EVENTS (%d):' % len(CHAN))
    for ev in CHAN:
        print(' ', ev)
    print()
    print('rule evals during channel run:')
    for rid in RULES:
        print('  %-30s t=%-4d f=%-4d e=%d' % (
            RULES[rid], meas.evaluations_true.get(rid, 0),
            meas.evaluations_false.get(rid, 0), meas.errors.get(rid, 0)))


def _run_region(code, RegionASTGenerator, CFGASTConverter, CFGCodeGenerator, generate_ast_v2, build_cfg):
    cfg = build_cfg(code)
    gen = RegionASTGenerator(cfg, top_level_code=code if code.co_name == '<module>' else None)
    ast_dict = gen.generate()
    py_ast = CFGASTConverter().convert(ast_dict)
    CFGCodeGenerator().generate(py_ast)


def _run_v2(code, RegionASTGenerator, CFGASTConverter, CFGCodeGenerator, generate_ast_v2, build_cfg):
    ast_dict_v2 = generate_ast_v2(build_cfg(code))
    py_ast_v2 = CFGASTConverter().convert(ast_dict_v2)
    CFGCodeGenerator().generate(py_ast_v2)


def run():
    rpc = _load_rpc()
    meas, want = _make_measurer(rpc, set(RULES))
    pycs = sorted(os.path.join(PYC_DIR, f) for f in os.listdir(PYC_DIR) if f.endswith('.pyc'))

    LOG = collections.defaultdict(list)
    EVALS = collections.Counter()
    _orig_evaluate = meas._evaluate

    def logged_evaluate(cand, frame, local_ns):
        if cand.rule_id not in want:
            _orig_evaluate(cand, frame, local_ns)
            return
        rid = cand.rule_id
        pre_t = meas.evaluations_true.get(rid, 0)
        pre_f = meas.evaluations_false.get(rid, 0)
        pre_e = meas.errors.get(rid, 0)
        try:
            subject = repr(eval(cand.subject_compiled, frame.f_globals, local_ns))
        except BaseException as exc:
            subject = 'ERR:%s' % type(exc).__name__
        _orig_evaluate(cand, frame, local_ns)
        d_t = meas.evaluations_true.get(rid, 0) - pre_t
        d_f = meas.evaluations_false.get(rid, 0) - pre_f
        d_e = meas.errors.get(rid, 0) - pre_e
        verdict = 'TRUE' if d_t else ('FALSE' if d_f else ('ERR' if d_e else '?'))
        EVALS[rid] += 1
        if len(LOG[rid]) < 40:
            LOG[rid].append('%s:%d@%s subj=%s -> %s' % (
                os.path.basename(meas.current_pyc or '?'), cand.line,
                frame.f_code.co_name, subject[:60], verdict))

    meas._evaluate = logged_evaluate

    from core.cfg import build_cfg
    from core.cfg.region_ast_generator import RegionASTGenerator
    from core.cfg.ast_converter import CFGASTConverter
    from core.cfg.code_generator import CFGCodeGenerator
    from core.cfg.ast_generator_v2 import generate_ast_v2

    # Iter produce->consume chain logger (control evidence)
    ITERLOG = []
    _orig_cif = CFGASTConverter._convert_iter_full

    def cif_wrapper(self, expr_dict):
        if len(ITERLOG) < 60:
            ITERLOG.append('CONSUME Iter pyc=%s inner=%s' % (
                os.path.basename(getattr(meas, 'current_pyc', '') or '?'),
                str(expr_dict.get('value', {}))[:60]))
        return _orig_cif(self, expr_dict)

    CFGASTConverter._convert_iter_full = cif_wrapper

    for pyc in pycs:
        print('--- running', os.path.basename(pyc))
        with open(pyc, 'rb') as fh:
            fh.read(16)
            code = marshal.load(fh)
        meas.begin_run(pyc)
        try:
            sys.settrace(meas.global_trace)
            try:
                _run_region(code, RegionASTGenerator, CFGASTConverter,
                            CFGCodeGenerator, generate_ast_v2, build_cfg)
            finally:
                sys.settrace(None)
        except BaseException as exc:
            print('  region fail %s: %s: %s' % (os.path.basename(pyc), type(exc).__name__, exc))
        try:
            sys.settrace(meas.global_trace)
            try:
                _run_v2(code, RegionASTGenerator, CFGASTConverter,
                        CFGCodeGenerator, generate_ast_v2, build_cfg)
            finally:
                sys.settrace(None)
        except BaseException as exc:
            print('  v2 fail %s: %s: %s' % (os.path.basename(pyc), type(exc).__name__, exc))
        meas.end_run()

    print()
    print('=' * 100)
    print('PER-RULE SUMMARY')
    for rid, sym in RULES.items():
        n_true = meas.evaluations_true.get(rid, 0)
        n_false = meas.evaluations_false.get(rid, 0)
        n_err = meas.errors.get(rid, 0)
        flipped = ' *** FLIPPED ***' if n_true else (' (no evals)' if not EVALS.get(rid) else '')
        print('%-30s %-13s evals=%-5d true=%-4d false=%-4d err=%d%s' % (
            sym, rid[5:13], EVALS.get(rid, 0), n_true, n_false, n_err, flipped))
        for entry in LOG[rid]:
            print('    ' + entry)

    print()
    print('ITER CONSUME CHAIN (%d):' % len(ITERLOG))
    for ev in ITERLOG:
        print(' ', ev)


if __name__ == '__main__':
    if '--build' in sys.argv:
        build()
    elif '--channel' in sys.argv:
        run_channel()
    else:
        run()
