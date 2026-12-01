# -*- coding: utf-8 -*-
"""R4b pfas probe builder + batch replica for the 12 t=0 targets.

--build : write probe sources to _r4b_probe_src/ and compile pycs to _r4b_probe_pyc/
--run   : batch replica — load universe once, instrument all 12 rules, run each
          probe pyc through both pipelines, print per-rule summary.
"""
import sys, os, json, marshal, struct, collections

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(REPO)
sys.path.insert(0, '.')
sys.path.insert(0, 'tools/completeness')

SRC_DIR = 'test_repros/stage3_scratch/_r4b_probe_src'
PYC_DIR = 'test_repros/stage3_scratch/_r4b_probe_pyc'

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
    'p1_lambda': "f = lambda x: x + 1\ng = lambda: (lambda y: y * 2)\nr = f(3) + g()(4)\n",
    'p2_iter': "g = (x * 2 for x in range(3))\nlst = [y for y in g]\nn = sum(lst)\n",
    'p3_annot_ternary': "c = 1\nx: int = (10 if c else 20)\ny = x + 1\n",
    'p4_slice': ("a = [1, 2, 3, 4, 5]\nx = a[1:4:2]\ny = a[::2]\nz = a[::-1]\n"
                 "a[1:3] = [9, 9]\nb = a[:]\n"),
    'p5_invert': 'u = 5\nv = ~u\nw = f"inv {~u}"\nq = ~(u > 2 and u < 10) or (u == 5 and u != 3)\n',
    'p6_yieldfrom': ("def g():\n    yield from range(3)\n\n\n"
                     "def h():\n    yield from g()\n\n\ns = sum(h())\n"),
    'p8_b113_flat': ("r = [x + y for x in [10] for y in range(3)]\n"
                     "q = [w for x in [10] for w in [20]]\nt = [z for z in (5,)]\n"),
    'p9_b68_trailing': ("try:\n    pass\nfinally:\n    pass\ntry:\n    x = len([1])\n"
                        "except Exception:\n    x = 0\n"),
    'p10_kop': ("a, b, c = 1, 2, 3\nr = [x for x in range(5) if a and b]\n"
                "q = [x or 0 for x in range(5) if c or b]\n"
                "s = {y for y in 'ab' if a and not b}\n"
                "d = {k: v for k, v in {} if a or c}\n"),
    'p11_truepol': ("def f(flag, a, b):\n    return a if not flag else b\n\n\n"
                    "def g(flag, a, b):\n    for i in range(3):\n"
                    "        return a if not flag else b\n\n\n"
                    "r1 = f(True, 1, 2)\nr2 = g(False, 3, 4)\n"),
    'p12_pre_store': ("def f(flag, a, b):\n    print((n := 1), a if flag else b)\n"
                      "    return n\n\n\nf(True, 1, 2)\n"),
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
    print('probes:', [os.path.basename(p)[:-4] for p in pycs])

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
    located = collections.defaultdict(list)
    for cand in candidates:
        if cand.rule_id in want:
            located[cand.rule_id].append(cand)
    for rid, cs in located.items():
        print('%-13s %-30s anchors=%d: %s' % (
            rid[5:13], RULES[rid], len(cs),
            sorted({(os.path.basename(c.file), c.line) for c in cs})))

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
        pre_pf = meas.projection_false.get(rid, 0)
        try:
            subject = repr(eval(cand.subject_compiled, frame.f_globals, local_ns))
        except BaseException as exc:
            subject = 'ERR:%s' % type(exc).__name__
        _orig_evaluate(cand, frame, local_ns)
        d_t = meas.evaluations_true.get(rid, 0) - pre_t
        d_f = meas.evaluations_false.get(rid, 0) - pre_f
        d_e = meas.errors.get(rid, 0) - pre_e
        d_pt = meas.projection_true.get(rid, 0) - pre_pt
        d_pf = meas.projection_false.get(rid, 0) - pre_pf
        verdict = 'TRUE' if d_t else ('FALSE' if d_f else ('ERR' if d_e else '?'))
        proj = 'T' if d_pt else ('F' if d_pf else None)
        EVALS[rid] += 1
        if verdict == 'TRUE':
            TRUES[rid] += 1
        if len(LOG[rid]) < 25:
            LOG[rid].append('%s:%d@%s %s subj=%s -> %s proj=%s' % (
                os.path.basename(meas.current_pyc or '?'), cand.line,
                frame.f_code.co_name, cand.file.replace('\\', '/').split('/')[-1],
                subject, verdict, proj))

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
    print('=' * 96)
    print('PER-RULE SUMMARY (probes only)')
    for rid, sym in RULES.items():
        n_eval = EVALS.get(rid, 0)
        n_true = meas.evaluations_true.get(rid, 0)
        n_false = meas.evaluations_false.get(rid, 0)
        n_pt = meas.projection_true.get(rid, 0)
        flipped = ' *** FLIPPED ***' if n_true else (' (no evals)' if not n_eval else '')
        print('%-30s %-13s evals=%-5d true=%-4d false=%-4d proj_true=%-3d%s' % (
            sym, rid[5:13], n_eval, n_true, n_false, n_pt, flipped))
        for entry in LOG[rid]:
            print('    ' + entry)


if __name__ == '__main__':
    if '--build' in sys.argv:
        build()
    else:
        run()
