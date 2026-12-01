# -*- coding: utf-8 -*-
"""R4b probe batch 5 (channel-informed).

Series:
  yf9-yf14  YieldFrom 4742  — bare (yield w) as UnaryOp/Compare/BinOp operand
             inside f-string replacement field -> Yield dict operand ->
             _get_dict_expr_precedence('Yield') -> 4742 TRUE (same rule as 2981)
             yf13 = (yield from w) control (SEND split -> expect fail)
             yf14 = bare (yield w) value control (2961 path, no operand)
  t12-t16   _TRUE_POLARITY 56597 — corpus-VDIA shapes (IfRegion value diamond,
             NOT TernaryRegion) with TRUE-polarity cond jump:
             t12: e01 f_b98_ternary_cross with `not d`  (IfExp+else, in while)
             t13: t12 minus the while nesting
             t15: IfExp test = not (a or b)
             t16: e02-style simple IfExp with not-boolop test
             t14: `return (a or b) or c` (or-outermost TRUE polarity jump)
  b17,b18,b20 _b68_machinery 5498 — machinery op inside the region's scanned
             trailing block (b5c skeleton + nested structures in finally):
             b17: nested try/except in finally + continue
             b18: with in finally + continue
             b20: try/except wrapping the guard continue
Extra corpus pycs measured for VDIA/B68 context: e01, e02, r7_12, n19.
Modes: --build | default run
"""
import sys, os, json, marshal, struct, collections, hashlib

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(REPO)
sys.path.insert(0, '.')
sys.path.insert(0, 'tools/completeness')

SRC_DIR = 'test_repros/stage3_scratch/_r4b_probe5_src'
PYC_DIR = 'test_repros/stage3_scratch/_r4b_probe5_pyc'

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
    # ---- yf-series: YieldFrom rule anchor 4742 (operand channel) ----
    'yf9_unop_yield': "def y(w):\n    yield f'{-(yield w)}'\n",
    'yf10_cmp_yield': "def y(w):\n    yield f'{(yield w) > 3}'\n",
    'yf11_binop_yield': "def y(w):\n    yield f'{(yield w) + 1}'\n",
    'yf13_yf_ctl': "def y(w):\n    yield f'{(yield from w)}'\n",
    'yf14_bare_yield': "def y(w):\n    yield f'{(yield w)}'\n",
    # ---- t-series: _TRUE_POLARITY 56597 via VDIA (IfRegion value diamond) ----
    't12_notd_while': (
        "def t12(a, b, c, d):\n"
        "    for i in range(3):\n"
        "        if i:\n"
        "            while i < 4:\n"
        "                return ((a or b) and c) if not d else 0\n"
        "    return 1\n"),
    't13_notd_nowhile': (
        "def t13(a, b, c, d):\n"
        "    for i in range(3):\n"
        "        if i:\n"
        "            return ((a or b) and c) if not d else 0\n"
        "    return 1\n"),
    't15_notbool': (
        "def t15(a, b, c, d):\n"
        "    for i in range(3):\n"
        "        if i:\n"
        "            while i < 4:\n"
        "                return (d if not (a or b) else 0)\n"
        "    return 1\n"),
    't16_simple_notbool': (
        "def t16(a, b, c):\n"
        "    for i in range(3):\n"
        "        if i:\n"
        "            return (c if not (a or b) else 0)\n"
        "    return 0\n"),
    't14_or_true': (
        "def t14(a, b, c):\n"
        "    for i in range(3):\n"
        "        if i:\n"
        "            return (a or b) or c\n"
        "    return 0\n"),
    # ---- b-series: _b68_machinery 5498 ----
    'b17_nested_try_fin': (
        "def b17(rows):\n"
        "    out = []\n"
        "    for r in rows:\n"
        "        try:\n"
        "            if r < 0:\n"
        "                raise ValueError(r)\n"
        "        finally:\n"
        "            if r < 0:\n"
        "                try:\n"
        "                    q = r + 1\n"
        "                except Exception:\n"
        "                    q = 0\n"
        "                continue\n"
        "        out.append(r)\n"
        "    return out\n"),
    'b18_with_in_fin': (
        "def b18(ctx, rows):\n"
        "    out = []\n"
        "    for r in rows:\n"
        "        try:\n"
        "            if r < 0:\n"
        "                raise ValueError(r)\n"
        "        finally:\n"
        "            if r < 0:\n"
        "                with ctx:\n"
        "                    out.append(r)\n"
        "                continue\n"
        "        out.append(r)\n"
        "    return out\n"),
    'b20_nested_except': (
        "def b20(rows):\n"
        "    out = []\n"
        "    for r in rows:\n"
        "        try:\n"
        "            if r < 0:\n"
        "                raise ValueError(r)\n"
        "        finally:\n"
        "            try:\n"
        "                if r < 0:\n"
        "                    continue\n"
        "            except Exception:\n"
        "                pass\n"
        "        out.append(r)\n"
        "    return out\n"),
}

EXTRA_PYCS = [
    'test_repros/round3/e01_g1_b98_matrix.pyc',
    'test_repros/round3/e02_g1_b98_hosts.pyc',
    'test_repros/round7/r7_12_boolop_nest.pyc',
    'test_repros/round13_b1/n19_spec_battery.pyc',
]


def build():
    os.makedirs(SRC_DIR, exist_ok=True)
    os.makedirs(PYC_DIR, exist_ok=True)
    manifest = {}
    for name, src in PROBES.items():
        sp = os.path.join(SRC_DIR, name + '.py')
        pp = os.path.join(PYC_DIR, name + '.pyc')
        with open(sp, 'w', encoding='utf-8') as fh:
            fh.write(src)
        c1 = compile(src, name + '.py', 'exec')
        c2 = compile(src, name + '.py', 'exec')
        assert marshal.dumps(c1) == marshal.dumps(c2), name
        blob = (importlib_magic() + struct.pack('<III', 0, 0, len(src.encode('utf-8')))
                + marshal.dumps(c1))
        with open(pp, 'wb') as fh:
            fh.write(blob)
        manifest[name] = hashlib.sha256(blob).hexdigest()[:16]
        print('built %-22s sha16=%s' % (name, manifest[name]))
    with open(os.path.join(PYC_DIR, '_manifest.json'), 'w') as fh:
        json.dump(manifest, fh, indent=1)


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


def run():
    rpc = _load_rpc()
    meas, want = _make_measurer(rpc, set(RULES))

    from core.cfg import build_cfg
    from core.cfg.region_ast_generator import RegionASTGenerator
    from core.cfg.ast_converter import CFGASTConverter
    from core.cfg.code_generator import CFGCodeGenerator
    from core.cfg.ast_generator_v2 import generate_ast_v2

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
        if len(LOG[rid]) < 60:
            LOG[rid].append('%s:%d@%s subj=%s -> %s' % (
                os.path.basename(meas.current_pyc or '?'), cand.line,
                frame.f_code.co_name, subject[:60], verdict))

    meas._evaluate = logged_evaluate

    # ---- VDIA instrumentation ----
    VDIA = []

    def _ops(block, n=9):
        try:
            return [i.opname for i in block.instructions[:n]]
        except BaseException:
            return '?'

    _orig_vdia = RegionASTGenerator._try_build_value_diamond_return

    def wrapped_vdia(self, region):
        res = _orig_vdia(self, region)
        try:
            nelse = len(region.else_blocks) if getattr(region, 'else_blocks', None) else 0
            entry = region.entry.start_offset if getattr(region, 'entry', None) else None
            if len(VDIA) < 80:
                VDIA.append('%s | entry=%s else=%d eblk=%s mblk=%s -> %s' % (
                    os.path.basename(getattr(meas, 'current_pyc', '') or '?'),
                    entry, nelse,
                    _ops(region.entry) if getattr(region, 'entry', None) else None,
                    _ops(region.merge_block) if getattr(region, 'merge_block', None) else None,
                    'BUILT' if res else 'None'))
        except BaseException as exc:
            if len(VDIA) < 80:
                VDIA.append('VDIA-log-err %s' % exc)
        return res

    RegionASTGenerator._try_build_value_diamond_return = wrapped_vdia

    # ---- B68 instrumentation ----
    B68LOG = []
    _orig_b68 = RegionASTGenerator._b68_is_tryfin_tail_releasable

    def wrapped_b68(self, block, region):
        res = _orig_b68(self, block, region)
        if len(B68LOG) < 80:
            try:
                B68LOG.append('%s | blk@%s ops=%s -> %s' % (
                    os.path.basename(getattr(meas, 'current_pyc', '') or '?'),
                    block.start_offset, _ops(block, 10), 'REL' if res else 'deny'))
            except BaseException as exc:
                B68LOG.append('B68-log-err %s' % exc)
        return res

    RegionASTGenerator._b68_is_tryfin_tail_releasable = wrapped_b68

    pycs = sorted(os.path.join(PYC_DIR, f) for f in os.listdir(PYC_DIR) if f.endswith('.pyc'))
    pycs += [p for p in EXTRA_PYCS if os.path.exists(p)]

    def run_pair(code):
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

    for pyc in pycs:
        print('--- running', os.path.basename(pyc))
        with open(pyc, 'rb') as fh:
            fh.read(16)
            code = marshal.load(fh)
        meas.begin_run(pyc)
        run_pair(code)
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
    print('VDIA BUILDS (%d):' % len(VDIA))
    for ev in VDIA:
        print(' ', ev)
    print()
    print('B68 CHECKS (%d):' % len(B68LOG))
    for ev in B68LOG:
        print(' ', ev)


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


if __name__ == '__main__':
    if '--build' in sys.argv:
        build()
    else:
        run()
