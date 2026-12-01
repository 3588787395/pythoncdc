# -*- coding: utf-8 -*-
"""R4b probe batch 6: YieldFrom rule (RULE-0453cb2cf048) final flip attempt.

probe5 finding: simple `def y(w): yield f'{-(yield w)}'` hosts produce NO raw
FV dicts (zero 2981/4742 evals). n19's deep host (for/if/while -> return in a
generator, `yield i` trailer) DOES route raw FV dicts into
_generate_formatted_value_from_dict:4255 (channel-proven for Yield/Await).

Here: n19 host with operand-wrapped bare yields so a UnaryOp/Compare/BinOp
dict wraps the Yield dict -> GDEP(Yield) -> anchor 4742 TRUE (same rule as
2981). Controls keep the bare-yield (2961 path, no 4742).
Modes: --build | default run
"""
import sys, os, json, marshal, struct, collections, hashlib

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(REPO)
sys.path.insert(0, '.')
sys.path.insert(0, 'tools/completeness')

SRC_DIR = 'test_repros/stage3_scratch/_r4b_probe6_src'
PYC_DIR = 'test_repros/stage3_scratch/_r4b_probe6_pyc'

RULES = {
    "RULE-0453cb2cf048": "YieldFrom",
}

HOST = (
    "def {name}(i, w):\n"
    "    for j in range(3):\n"
    "        if j:\n"
    "            while j:\n"
    "                {body}\n"
    "    yield i\n")

PROBES = {
    # operand-wrapped bare yield in SPEC nested replacement field
    'yf15_spec_unop': HOST.format(name='yf15', body="return f'{j:>{-(yield w)}}'"),
    # operand-wrapped bare yield in VALUE position
    'yf16_val_unop': HOST.format(name='yf16', body="return f'{-(yield w)}'"),
    # bare-yield controls (n19 channel shape, 2961 path, expect no 4742 TRUE)
    'yf17_spec_bare': HOST.format(name='yf17', body="return f'{j:>{(yield w)}}'"),
    'yf20_val_bare': HOST.format(name='yf20', body="return f'{(yield w)}'"),
    # compare/binop operand variants in SPEC
    'yf18_spec_cmp': HOST.format(name='yf18', body="return f'{j:>{((yield w) > 3)}}'"),
    'yf19_spec_binop': HOST.format(name='yf19', body="return f'{j:>{((yield w) + 1)}}'"),
    # yield-from control (SEND split -> expect fail)
    'yf21_spec_yf': HOST.format(name='yf21', body="return f'{j:>{(yield from w)}}'"),
}

EXTRA_PYCS = [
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
        print('built %-18s sha16=%s' % (name, manifest[name]))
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
        if len(LOG[rid]) < 120:
            LOG[rid].append('%s:%d@%s subj=%s -> %s' % (
                os.path.basename(meas.current_pyc or '?'), cand.line,
                frame.f_code.co_name, subject[:60], verdict))

    meas._evaluate = logged_evaluate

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
    for rid, sym in RULES.items():
        n_true = meas.evaluations_true.get(rid, 0)
        n_false = meas.evaluations_false.get(rid, 0)
        n_err = meas.errors.get(rid, 0)
        flipped = ' *** FLIPPED ***' if n_true else (' (no evals)' if not EVALS.get(rid) else '')
        print('%-12s %-13s evals=%-5d true=%-4d false=%-4d err=%d%s' % (
            sym, rid[5:13], EVALS.get(rid, 0), n_true, n_false, n_err, flipped))
        for entry in LOG[rid]:
            print('    ' + entry)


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
