# -*- coding: utf-8 -*-
"""R4b probe batch 3: near-flip shapes for Slice/YieldFrom (f-string gap),
_TRUE_POLARITY (value-diamond + not-cond), _pre_store (walrus in ternary cond
of call-prefixed ternary), UNARY_INVERT (60495 preload via subscript-assign),
_b68 (machinery in trailing block), Iter (v2 control)."""
import sys, os, json, marshal, struct, collections

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(REPO)
sys.path.insert(0, '.')
sys.path.insert(0, 'tools/completeness')

SRC_DIR = 'test_repros/stage3_scratch/_r4b_probe3_src'
PYC_DIR = 'test_repros/stage3_scratch/_r4b_probe3_pyc'

RULES = {
    "RULE-4773744d80c4": "<lambda>",
    "RULE-d46e58a97d98": "Iter",
    "RULE-1dc9e2f98754": "Slice",
    "RULE-097f2c50ba6b": "UNARY_INVERT",
    "RULE-0453cb2cf048": "YieldFrom",
    "RULE-e4932ccfc508": "_b68_machinery",
    "RULE-d0e49b29cc07": "_TRUE_POLARITY_COND_JUMP_OPS",
    "RULE-1ebd3fdc3786": "_pre_store_ops",
    "RULE-4743f0da62f0": "_b113_stop_ops",
}

PROBES = {
    # Slice: raw Subscript with Tuple-of-Slices via f-string spec / value gap
    'p3_slice': (
        "def s1(a, v):\n"
        "    r = f'{v:{a[1:2, ::3]}}'\n"
        "    return r\n"
        "def s2(a):\n"
        "    r = f'{a[1:2, ::3]}'\n"
        "    return r\n"
        "def s3(a, v):\n"
        "    r = f'{v:{a[1:2]}}'\n"
        "    return r\n"),
    # YieldFrom: yield-from inside f-string spec / value (legal in 3.11)
    'p3_yieldfrom': (
        "def yf1(x, y):\n"
        "    yield f'{x:{(yield from y)}}'\n"
        "def yf2(x):\n"
        "    yield f'{(yield from x)}'\n"
        "def yf3(x, y):\n"
        "    r = f'{x:{(yield from y)}}'\n"
        "    yield r\n"),
    # _TRUE_POLARITY: e01 f_b98_return_pos replica with `not` cond
    'p3_truepol': (
        "def t5(a, b, c):\n"
        "    for i in range(3):\n"
        "        if not i:\n"
        "            return (a or b) and c\n"
        "    return 0\n"
        "def t6(a, b, c):\n"
        "    for i in range(3):\n"
        "        if i == 1:\n"
        "            return (a or b) and c\n"
        "    return 0\n"
        "def t7(a, b, c, d):\n"
        "    for i in range(3):\n"
        "        if not (a and b):\n"
        "            return c\n"
        "    return d\n"),
    # _pre_store: walrus AS the ternary cond of a call-prefixed ternary
    'p3_pre_store': (
        "def w1(a, b, c, sink):\n"
        "    return sink(a if (n := b) else c)\n"
        "def w2(a, b, c, obj):\n"
        "    return obj.m(a if (n := b) else c)\n"
        "def w3(a, b, c):\n"
        "    return len(a if (n := b) else c)\n"
        "def w4(a, b, c, sink):\n"
        "    return sink(a if b else c)\n"),
    # UNARY_INVERT: 60495 preload group with UNARY_INVERT (subscript-assign)
    'p3_invert': (
        "def u5(d, i, a, b, c):\n"
        "    d[~i] = a if b else c\n"
        "    return d\n"
        "def u6(d, i, a, b, c):\n"
        "    d[~i] += a if b else c\n"
        "    return d\n"
        "def u7(x, a, b, c):\n"
        "    x[~0] = a if b else c\n"
        "    return x\n"),
    # _b68: machinery in a trailing block of a degenerate try/finally region
    'p3_b68': (
        "def b5(rows):\n"
        "    out = []\n"
        "    for r in rows:\n"
        "        try:\n"
        "            if r < 0:\n"
        "                raise ValueError(r)\n"
        "        finally:\n"
        "            if r < 0:\n"
        "                continue\n"
        "        try:\n"
        "            y = int(r)\n"
        "        except ValueError:\n"
        "            y = 0\n"
        "        out.append(y)\n"
        "    return out\n"
        "def b6(rows):\n"
        "    out = []\n"
        "    for r in rows:\n"
        "        try:\n"
        "            try:\n"
        "                x = int(r)\n"
        "            finally:\n"
        "                pass\n"
        "        except ValueError:\n"
        "            out.append(0)\n"
        "        else:\n"
        "            out.append(x)\n"
        "    return out\n"
        "def b7(ctx):\n"
        "    with ctx:\n"
        "        try:\n"
        "            x = 1\n"
        "        finally:\n"
        "            pass\n"
        "    return x\n"),
    # Iter: v2 pipeline for-loop control (461-eval family)
    'p3_iter': (
        "def it1(xs):\n"
        "    t = 0\n"
        "    for x in xs:\n"
        "        t += x\n"
        "    return t\n"
        "def it2(xs):\n"
        "    return [y for y in xs]\n"),
}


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
        if len(LOG[rid]) < 30:
            LOG[rid].append('%s:%d@%s subj=%s -> %s' % (
                os.path.basename(meas.current_pyc or '?'), cand.line,
                frame.f_code.co_name, subject[:70], verdict))

    meas._evaluate = logged_evaluate

    from core.cfg import build_cfg
    from core.cfg.region_ast_generator import RegionASTGenerator
    from core.cfg.ast_converter import CFGASTConverter
    from core.cfg.code_generator import CFGCodeGenerator
    from core.cfg.ast_generator_v2 import generate_ast_v2

    def run_pyc(pyc):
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

    for pyc in pycs:
        print('--- running', os.path.basename(pyc))
        run_pyc(pyc)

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


if __name__ == '__main__':
    if '--build' in sys.argv:
        build()
    else:
        run()
