# -*- coding: utf-8 -*-
"""Corpus trace for the 9 unresolved R4b pfas rules: which corpus pyc evaluates
each anchor, with per-pyc eval counts and first-TRUE tracking.

Usage: python -X utf8 _r4b_corpus_trace.py [pyc_dir]
"""
# --rules sym1,sym2  : subset by short symbol name (e.g. UNARY_INVERT,YieldFrom)
# --report PATH      : dump full per-(rule,pyc) JSON report at the end
import sys, os, marshal, collections, json

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(REPO)
sys.path.insert(0, '.')
sys.path.insert(0, 'tools/completeness')

ARG = 'test_repros/stage3_scratch/_r4b_corpus_pycs.txt'
RULE_ARG = None
REPORT = None
argv = sys.argv[1:]
i = 0
while i < len(argv):
    a = argv[i]
    if a == '--rules':
        i += 1
        RULE_ARG = set(argv[i].split(','))
    elif a == '--report':
        i += 1
        REPORT = argv[i]
    else:
        ARG = a
    i += 1

import rule_proof_check as rpc

if ARG.endswith('.txt'):
    with open(ARG, encoding='utf-8') as fh:
        pycs = [ln.strip() for ln in fh if ln.strip()]
    print('corpus pycs: %d from list %s' % (len(pycs), ARG))
else:
    pycs = []
    for f in sorted(os.listdir(ARG)):
        if f.endswith('.pyc'):
            pycs.append(os.path.join(ARG, f))
    print('corpus pycs: %d from %s' % (len(pycs), ARG))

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

RULES = {
    "RULE-d46e58a97d98": "Iter",
    "RULE-1dc9e2f98754": "Slice",
    "RULE-097f2c50ba6b": "UNARY_INVERT",
    "RULE-0453cb2cf048": "YieldFrom",
    "RULE-4743f0da62f0": "_b113_stop_ops",
    "RULE-e4932ccfc508": "_b68_machinery",
    "RULE-aca0cb9d01d5": "_kop_names",
    "RULE-d0e49b29cc07": "_TRUE_POLARITY_COND_JUMP_OPS",
    "RULE-1ebd3fdc3786": "_pre_store_ops",
}
if RULE_ARG:
    RULES = {k: v for k, v in RULES.items() if v in RULE_ARG}
    print('rule subset:', sorted(RULES.values()))
want = set(RULES)

meas = rpc.Measurer(candidates_by_line, candidates)

# per (rule, pyc) counters
EVALS = collections.Counter()      # (rid, pycname)
TRUES = collections.Counter()      # (rid, pycname)
FIRST_TRUE = {}                    # rid -> (pycname, line, subj)
SAMPLE = collections.defaultdict(list)  # rid -> capped sample log

_orig_evaluate = meas._evaluate


def logged_evaluate(cand, frame, local_ns):
    if cand.rule_id not in want:
        _orig_evaluate(cand, frame, local_ns)
        return
    rid = cand.rule_id
    pycname = os.path.basename(meas.current_pyc or '?')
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
    EVALS[(rid, pycname)] += 1
    if verdict == 'TRUE':
        TRUES[(rid, pycname)] += 1
        if rid not in FIRST_TRUE:
            FIRST_TRUE[rid] = (pycname, cand.line, subject)
    if len(SAMPLE[rid]) < 40:
        SAMPLE[rid].append('%s:%d@%s subj=%s -> %s projT=%s' % (
            pycname, cand.line, frame.f_code.co_name, subject[:70], verdict, bool(d_pt)))


meas._evaluate = logged_evaluate

from core.cfg import build_cfg
from core.cfg.region_ast_generator import RegionASTGenerator
from core.cfg.ast_converter import CFGASTConverter
from core.cfg.code_generator import CFGCodeGenerator
from core.cfg.ast_generator_v2 import generate_ast_v2

fails = collections.Counter()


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
        fails[('region', os.path.basename(pyc))] += 1
    try:
        sys.settrace(meas.global_trace)
        try:
            ast_dict_v2 = generate_ast_v2(build_cfg(code))
            py_ast_v2 = CFGASTConverter().convert(ast_dict_v2)
            CFGCodeGenerator().generate(py_ast_v2)
        finally:
            sys.settrace(None)
    except BaseException as exc:
        fails[('legacy', os.path.basename(pyc))] += 1
    meas.end_run()


for i, pyc in enumerate(pycs):
    run_pyc(pyc)
    if (i + 1) % 20 == 0:
        print('... %d/%d' % (i + 1, len(pycs)), flush=True)

print()
print('=' * 100)
for rid, sym in RULES.items():
    per_pyc = [(pn, EVALS[(rid, pn)], TRUES[(rid, pn)]) for (r, pn) in EVALS if r == rid]
    per_pyc.sort(key=lambda x: -x[1])
    n_true = meas.evaluations_true.get(rid, 0)
    n_pt = meas.projection_true.get(rid, 0)
    print('%-30s %-13s pycs_with_evals=%-4d true=%-4d proj_true=%-3d' % (
        sym, rid[5:13], len(per_pyc), n_true, n_pt))
    top = per_pyc[:12]
    for pn, ev, tr in top:
        mark = ' *** TRUE=%d ***' % tr if tr else ''
        print('    %-44s evals=%-5d%s' % (pn, ev, mark))
    if rid in FIRST_TRUE:
        print('    FIRST TRUE: %s line=%s subj=%s' % FIRST_TRUE[rid])
    print('    sample (first %d):' % len(SAMPLE[rid]))
    for s in SAMPLE[rid][:12]:
        print('      ' + s)

if fails:
    print()
    print('pipeline failures:')
    for (pipe, pn), n in sorted(fails.items()):
        print('  %s %s x%d' % (pipe, pn, n))

if REPORT:
    report = {'rules': {}}
    for rid, sym in RULES.items():
        per_pyc = sorted({pn for (r, pn) in EVALS if r == rid})
        report['rules'][rid] = {
            'symbol': sym,
            'total_true': meas.evaluations_true.get(rid, 0),
            'total_false': meas.evaluations_false.get(rid, 0),
            'proj_true': meas.projection_true.get(rid, 0),
            'first_true': FIRST_TRUE.get(rid),
            'per_pyc_evals': {pn: EVALS[(rid, pn)] for pn in per_pyc},
            'per_pyc_trues': {pn: TRUES[(rid, pn)] for pn in per_pyc if TRUES[(rid, pn)]},
            'sample': SAMPLE[rid][:40],
        }
    with open(REPORT, 'w', encoding='utf-8') as fh:
        json.dump(report, fh, indent=1, ensure_ascii=False)
    print('report ->', REPORT)
