# -*- coding: utf-8 -*-
"""R4b probe batch 2: mechanism-discovery probes for the remaining pfas rules.

--build : write probe sources to _r4b_probe2_src/ + compile pycs to _r4b_probe2_pyc/
--run   : instrument 12 rules (Measurer) + direct wrappers
          (raw-dict entry tracebacks at cg._generate_expression, _b113 windows,
          _b247 instrs, _b68 blocks, value-diamond fingerprints), run probes,
          then run corpus diag pycs with diagnostics only.
"""
import sys, os, json, marshal, struct, collections

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(REPO)
sys.path.insert(0, '.')
sys.path.insert(0, 'tools/completeness')

SRC_DIR = 'test_repros/stage3_scratch/_r4b_probe2_src'
PYC_DIR = 'test_repros/stage3_scratch/_r4b_probe2_pyc'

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
    "RULE-d0e49b29cc07": "_TRUE_POLARITY_COND_JUMP_OPS",
    "RULE-1ebd3fdc3786": "_pre_store_ops",
}

PROBES = {
    # __NESTED_FUNC__: cg:3083 ASTName branch, name from pyc names
    'q1_nested_func': '__NESTED_FUNC__ = 42\nr = __NESTED_FUNC__ + 1\nprint(r)\n',
    # Slice: cg:2915 via Tuple-of-Slices slice elts (cg:2902 iterates elts)
    'q2_slice_tuple': (
        "def f(a, d, m):\n"
        "    x = a[1:2, ::3]\n"
        "    y = d['k', 0:1]\n"
        "    z = m[::2, 5]\n"
        "    w = a[0, 1]\n"
        "    v = a[(0, 1), 2:3]\n"
        "    return x, y, z, w, v\n"
        "t = f([1, 2, 3, 4, 5], {'k': 1}, [1, 2, 3])\n"),
    # _pre_store_ops: rag:59341 STORE in raw ternary-cond of call-prefixed ternary
    'q3_pre_store': (
        "def v0(a, b, c):\n"
        "    def sink(x):\n"
        "        return x * 2\n"
        "    for i in range(3):\n"
        "        if i:\n"
        "            while i:\n"
        "                return sink(a if b else c)\n"
        "    return 0\n"
        "def v1(a, b, c):\n"
        "    def sink2(x, y):\n"
        "        return x + y\n"
        "    for i in range(3):\n"
        "        if i:\n"
        "            while i:\n"
        "                return sink2((n := 1), a if b else c)\n"
        "    return 0\n"
        "def v2(obj, a, b, c):\n"
        "    for i in range(3):\n"
        "        if i:\n"
        "            while i:\n"
        "                return obj.m((n := 1), a if b else c)\n"
        "    return 0\n"
        "def v3(a, b, c):\n"
        "    for i in range(3):\n"
        "        if i:\n"
        "            while i:\n"
        "                return len((n := [1]), a if b else c)\n"
        "    return 0\n"),
    # _TRUE_POLARITY: rag:56597 cond last in TRUE-polarity set inside value diamond
    'q4_truepol': (
        "def t1(a, b, c, d):\n"
        "    for i in range(3):\n"
        "        return (a and b) or (c and d)\n"
        "def t4(a, b, c):\n"
        "    for i in range(3):\n"
        "        if i == 1:\n"
        "            return (a or b) and c\n"
        "    return 0\n"
        "def t3(a, b, c, d):\n"
        "    if a:\n"
        "        return b or (c and d)\n"
        "    return 0\n"),
    # _kop_names: comp_gen:3977 B247 mixed kop+bounce element window
    'q5_kop': (
        "def k1(xs, x, y, z):\n"
        "    a = [('p' if x else 'q') and (y or z) for x in xs]\n"
        "    return a\n"
        "def k2(it, a, b, h, c, d):\n"
        "    u = {(a if c else d): (b or h(a)) for a in it}\n"
        "    return u\n"
        "def k3(xs, x, y, z):\n"
        "    b = [(x or y) and ('p' if z else 'q') for x in xs]\n"
        "    return b\n"),
    # _b113_stop_ops: comp_gen:2379 window start at stop op
    'q6_b113': (
        "def q6a(a):\n"
        "    g = (y := x * 2 for x in a)\n"
        "    return list(g)\n"
        "def q6b(xs):\n"
        "    r = [x if x else 9 for x in xs if x]\n"
        "    return r\n"
        "def q6c(a):\n"
        "    s = [w for x in [1] for w in (x, x)]\n"
        "    return s\n"),
    # _b68_machinery: rag:5498 trailing block containing machinery op
    'q7_b68': (
        "def b1(ctx):\n"
        "    try:\n"
        "        x = 1\n"
        "    finally:\n"
        "        pass\n"
        "    with ctx:\n"
        "        y = 2\n"
        "    return x + y\n"
        "def b2():\n"
        "    try:\n"
        "        x = 1\n"
        "    finally:\n"
        "        pass\n"
        "    try:\n"
        "        y = len([1])\n"
        "    except Exception:\n"
        "        y = 0\n"
        "    return x + y\n"
        "def b3(ctx):\n"
        "    with ctx:\n"
        "        try:\n"
        "            x = 1\n"
        "        finally:\n"
        "            pass\n"
        "    return x\n"),
    # UNARY_INVERT: 60495/60701 preload; 52096/52869 transform blocks
    'q8_invert': (
        "def u1(a, b, c, x, sink):\n"
        "    return sink(~x, a if b else c)\n"
        "def u2(a, b, c, d):\n"
        "    return ~(a and b) or (c and d)\n"
        "def u3(a, b, c):\n"
        "    return ~(a if b else c)\n"
        "def u4(a, b, c, x, sink):\n"
        "    return sink(not x, a if b else c)\n"),
    # Iter / YieldFrom raw-dict entry discovery
    'q9_iter': (
        "def g2(x):\n"
        "    for v in x:\n"
        "        yield v\n"
        "lst = [i for i in g2(range(3))]\n"
        "st = {i for i in g2(range(3))}\n"
        "dc = {i: i for i in g2(range(3))}\n"),
    'q10_yieldfrom': (
        "def g(x):\n"
        "    yield from x\n"
        "def h():\n"
        "    yield from range(3)\n"
        "s = sum(h())\n"),
    # SETUP_ANNOTATIONS replication (already flipped by p3; re-confirm here)
    'q11_annot': "c = 1\nx: int = (10 if c else 20)\ny = x + 1\n",
}

CORPUS_DIAG = [
    'test_repros/round3/e01_g1_b98_matrix.pyc',
    'test_repros/round3/e02_g1_b98_hosts.pyc',
    'test_repros/round7/r7_12_boolop_nest.pyc',
    'test_repros/round13_b1/n12_comp_battery.pyc',
    'test_repros/round13_b1/n19_spec_battery.pyc',
    'test_repros/round10/r10_21_fin_loopctrl.pyc',
    'test_repros/round8/rv8_02_with_tryfin_constret.pyc',
    'test_repros/round5/r5_13_comp_return.pyc',
    'test_repros/round13_b1/n01_expr_medley.pyc',
]


def build():
    from importlib.util import MAGIC_NUMBER
    os.makedirs(SRC_DIR, exist_ok=True)
    os.makedirs(PYC_DIR, exist_ok=True)
    import hashlib
    out = {}
    for name, src in PROBES.items():
        src_path = os.path.join(SRC_DIR, name + '.py')
        with open(src_path, 'w', encoding='utf-8', newline='\n') as fh:
            fh.write(src)
        src_bytes = src.encode('utf-8')
        code = compile(src, os.path.abspath(src_path), 'exec')
        code2 = compile(src, os.path.abspath(src_path), 'exec')
        assert marshal.dumps(code) == marshal.dumps(code2), name
        body = MAGIC_NUMBER + struct.pack('<III', 0, 0, len(src_bytes)) + marshal.dumps(code)
        pyc_path = os.path.join(PYC_DIR, name + '.pyc')
        with open(pyc_path, 'wb') as fh:
            fh.write(body)
        with open(pyc_path, 'rb') as fh:
            assert fh.read() == body
        out[name] = hashlib.sha256(body).hexdigest()[:16]
    print(json.dumps(out, indent=1))
    print('built %d probes' % len(out))


def run():
    import rule_proof_check as rpc
    pycs = sorted(os.path.join(PYC_DIR, f) for f in os.listdir(PYC_DIR) if f.endswith('.pyc'))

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
    want = set(RULES)

    meas = rpc.Measurer(candidates_by_line, candidates)
    LOG = collections.defaultdict(list)
    EVALS = collections.Counter()
    TRUES = collections.Counter()

    _orig_evaluate = meas._evaluate

    def logged_evaluate(cand, frame, local_ns):
        if cand.rule_id not in want:
            _orig_evaluate(cand, frame, local_ns)
            return
        rid = cand.rule_id
        pre_t = meas.evaluations_true.get(rid, 0)
        pre_f = meas.evaluations_false.get(rid, 0)
        pre_e = meas.errors.get(rid, 0)
        pre_pt = meas.projection_true.get(rid, 0)
        try:
            subject = repr(eval(cand.subject_compiled, frame.f_globals, local_ns))
        except BaseException as exc:
            subject = 'ERR:%s' % type(exc).__name__
        _orig_evaluate(cand, frame, local_ns)
        d_t = meas.evaluations_true.get(rid, 0) - pre_t
        d_f = meas.evaluations_false.get(rid, 0) - pre_f
        d_e = meas.errors.get(rid, 0) - pre_e
        d_pt = meas.projection_true.get(rid, 0) - pre_pt
        verdict = 'TRUE' if d_t else ('FALSE' if d_f else ('ERR' if d_e else '?'))
        EVALS[rid] += 1
        if verdict == 'TRUE':
            TRUES[rid] += 1
        if len(LOG[rid]) < 25:
            LOG[rid].append('%s:%d@%s subj=%s -> %s projT=%s' % (
                os.path.basename(meas.current_pyc or '?'), cand.line,
                frame.f_code.co_name, subject[:80], verdict, bool(d_pt)))

    meas._evaluate = logged_evaluate

    from core.cfg import build_cfg
    from core.cfg.region_ast_generator import RegionASTGenerator
    from core.cfg.ast_converter import CFGASTConverter
    from core.cfg.code_generator import CFGCodeGenerator
    from core.cfg.ast_generator_v2 import generate_ast_v2
    from core.cfg.comprehension_generator import ComprehensionGenerator

    # ---------- direct wrappers: mechanism diagnostics ----------
    RAWDICT = collections.defaultdict(list)    # node type -> entry log
    RAWCNT = collections.Counter()
    B113 = []                                  # window logs
    B247 = []                                  # instr logs
    B68 = []                                   # block logs
    VDIA = []                                  # value-diamond fingerprints

    _orig_ge = CFGCodeGenerator._generate_expression

    def wrapped_ge(self, node, parent_precedence=0):
        if isinstance(node, dict):
            t = node.get('type', '?')
            f = sys._getframe(1)
            if f.f_code.co_name != '_generate_expression':
                RAWCNT[t] += 1
                if len(RAWDICT[t]) < 6:
                    stack = []
                    g = sys._getframe(1)
                    for _ in range(4):
                        if g is None:
                            break
                        stack.append('%s:%d' % (g.f_code.co_name, g.f_lineno))
                        g = g.f_back
                    RAWDICT[t].append('%s | %s' % (
                        os.path.basename(getattr(meas, 'current_pyc', '') or '?'),
                        ' <- '.join(stack)))
        return _orig_ge(self, node, parent_precedence)

    CFGCodeGenerator._generate_expression = wrapped_ge

    _orig_b113 = ComprehensionGenerator._b113_extract_flat_clauses

    def wrapped_b113(self, all_instrs, start_idx, end_idx):
        res = _orig_b113(self, all_instrs, start_idx, end_idx)
        if len(B113) < 80:
            ops = [i.opname for i in all_instrs[start_idx:min(start_idx + 8, end_idx)]]
            B113.append('%s | start=%d end=%d first8=%s flats=%d newend=%s' % (
                os.path.basename(getattr(meas, 'current_pyc', '') or '?'),
                start_idx, end_idx, ops, len(res[0]) if res else -1,
                res[1] if res else None))
        return res

    ComprehensionGenerator._b113_extract_flat_clauses = wrapped_b113

    _orig_b247 = ComprehensionGenerator._b247_mixed_boolchain

    def wrapped_b247(self, instrs):
        res = _orig_b247(self, instrs)
        if len(B247) < 60:
            ops = [i.opname for i in instrs[:12]]
            B247.append('%s | n=%d ops=%s -> %s' % (
                os.path.basename(getattr(meas, 'current_pyc', '') or '?'),
                len(instrs), ops, 'HIT' if res else 'None'))
        return res

    ComprehensionGenerator._b247_mixed_boolchain = wrapped_b247

    _orig_vdia = RegionASTGenerator._try_build_value_diamond_return

    def wrapped_vdia(self, region):
        res = _orig_vdia(self, region)
        try:
            nelse = len(region.else_blocks) if getattr(region, 'else_blocks', None) else 0
            entry = region.entry.start_offset if getattr(region, 'entry', None) else None
            if len(VDIA) < 60:
                VDIA.append('%s | entry=%s else_blocks=%d -> %s' % (
                    os.path.basename(getattr(meas, 'current_pyc', '') or '?'),
                    entry, nelse,
                    'BUILT' if res else 'None'))
        except BaseException:
            pass
        return res

    RegionASTGenerator._try_build_value_diamond_return = wrapped_vdia

    # ---------- pipeline runner ----------
    def run_pyc(pyc, label=''):
        with open(pyc, 'rb') as fh:
            fh.read(16)
            code = marshal.load(fh)
        meas.begin_run(pyc)
        try:
            sys.settrace(meas.global_trace)
            try:
                cfg = build_cfg(code)
                gen = RegionASTGenerator(cfg, top_level_code=code if code.co_name == '<module>' else None)
                ast_dict = gen.generate()
                py_ast = CFGASTConverter().convert(ast_dict)
                CFGCodeGenerator().generate(py_ast)
            finally:
                sys.settrace(None)
        except BaseException as exc:
            print('  region fail %s: %s: %s' % (os.path.basename(pyc), type(exc).__name__, exc))
        try:
            sys.settrace(meas.global_trace)
            try:
                ast_dict_v2 = generate_ast_v2(build_cfg(code))
                py_ast_v2 = CFGASTConverter().convert(ast_dict_v2)
                CFGCodeGenerator().generate(py_ast_v2)
            finally:
                sys.settrace(None)
        except BaseException as exc:
            print('  legacy fail %s: %s: %s' % (os.path.basename(pyc), type(exc).__name__, exc))
        meas.end_run()

    # probes first (rule measurement)
    print('==== PROBES ====')
    for pyc in pycs:
        print('--- running', os.path.basename(pyc))
        run_pyc(pyc)
    probe_snapshot = {}
    for rid in RULES:
        probe_snapshot[rid] = (EVALS.get(rid, 0), TRUES.get(rid, 0),
                               meas.evaluations_true.get(rid, 0),
                               meas.evaluations_false.get(rid, 0),
                               meas.projection_true.get(rid, 0),
                               meas.errors.get(rid, 0))
    probe_log = {rid: list(LOG[rid]) for rid in RULES}

    print()
    print('=' * 100)
    print('PER-RULE SUMMARY (probes only)')
    for rid, sym in RULES.items():
        ev, tr, n_true, n_false, n_pt, n_err = probe_snapshot[rid]
        flipped = ' *** FLIPPED ***' if n_true else (' (no evals)' if not ev else '')
        print('%-30s %-13s evals=%-5d true=%-4d false=%-4d projT=%-3d err=%d%s' % (
            sym, rid[5:13], ev, n_true, n_false, n_pt, n_err, flipped))
        for entry in probe_log[rid]:
            print('    ' + entry)

    # corpus diag pycs (diagnostics only; counters continue but not reported as flips)
    print()
    print('==== CORPUS DIAG ====')
    for pyc in CORPUS_DIAG:
        if not os.path.exists(pyc):
            print('missing:', pyc)
            continue
        print('--- running', os.path.basename(pyc))
        run_pyc(pyc)

    print()
    print('=' * 100)
    print('RAW-DICT ENTRY POINTS at cg._generate_expression (non-recursive dict entries)')
    for t, n in RAWCNT.most_common(40):
        print('%-22s x%-5d' % (t, n))
        for e in RAWDICT[t][:4]:
            print('      ' + e)

    print()
    print('B113 WINDOWS (first %d):' % len(B113))
    for e in B113[:60]:
        print('   ' + e)

    print()
    print('B247 WINDOWS (first %d):' % len(B247))
    for e in B247[:40]:
        print('   ' + e)

    print()
    print('VALUE DIAMOND fingerprints (first %d):' % len(VDIA))
    for e in VDIA[:40]:
        print('   ' + e)


if __name__ == '__main__':
    if '--build' in sys.argv:
        build()
    else:
        run()
