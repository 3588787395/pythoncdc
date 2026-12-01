# -*- coding: utf-8 -*-
"""R4b: verify the EXTENDED_ARG witness RUN = r4b_extarg_flip.py's pyc.

Runs the official measurement structure (one run, region then v2) over ONLY
the r4b_extarg_flip.pyc and reports projection_true for RULE-9b74da19b3e2.
Also sweeps all 10 new corpus pycs the same way to show exactly which runs
observe the symbol (expect: extarg only).
"""
import collections, importlib.util, marshal, os, struct, sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(REPO)
sys.path.insert(0, '.')
sys.path.insert(0, 'tools/completeness')

RID = "RULE-9b74da19b3e2"

import rule_proof_check as rpc
UNIVERSE = rpc.load('.trae/specs/achieve-any-syntax-completeness/rounds/round13/rows/universe_v6_rebased.json')
_by_key, by_position = rpc.build_rule_index(UNIVERSE)
anchor_files = sorted({f for (f, _l, _k, _s) in by_position})
candidates, unmapped = [], []
for path in anchor_files:
    try:
        rpc._scan_file(path, by_position, candidates, unmapped)
    except BaseException as exc:
        print('parse error %s: %s' % (path, exc))
candidates_by_line = collections.defaultdict(list)
for cand in candidates:
    candidates_by_line[(cand.file, cand.line)].append(cand)
meas = rpc.Measurer(candidates_by_line, candidates)

from core.cfg import build_cfg
from core.cfg.region_ast_generator import RegionASTGenerator
from core.cfg.ast_converter import CFGASTConverter
from core.cfg.code_generator import CFGCodeGenerator
from core.cfg.ast_generator_v2 import generate_ast_v2

magic = importlib.util.MAGIC_NUMBER
NAMES = ['r4b_extarg_flip', 'r4b_setupann_flip', 'r4b_slice_flip', 'r4b_invert_flip',
         'r4b_nested_func_flip', 'r4b_kop_flip', 'r4b_pre_store_flip', 'r4b_truepol_flip',
         'r4b_b68_flip', 'r4b_yieldfrom_flip']

for name in NAMES:
    src_path = os.path.join('test_repros', 'round13_b1', name + '.py')
    src = open(src_path, encoding='utf-8').read()
    code = compile(src, src_path, 'exec')
    # official run structure: one run, region then v2
    meas.begin_run(src_path)
    try:
        sys.settrace(meas.global_trace)
        try:
            cfg = build_cfg(code)
            gen = RegionASTGenerator(cfg, top_level_code=code if code.co_name == '<module>' else None)
            py_ast = CFGASTConverter().convert(gen.generate())
            CFGCodeGenerator().generate(py_ast)
        finally:
            sys.settrace(None)
    except BaseException as exc:
        print('%s: region EXC %r' % (name, exc))
    try:
        sys.settrace(meas.global_trace)
        try:
            ast_v2 = generate_ast_v2(build_cfg(code))
            py_ast2 = CFGASTConverter().convert(ast_v2)
            CFGCodeGenerator().generate(py_ast2)
        finally:
            sys.settrace(None)
    except BaseException as exc:
        print('%s: v2 EXC %r' % (name, exc))
    meas.end_run()
    print('%-24s proj_true=%d evals_true=%d evals_false=%d' % (
        name, meas.projection_true.get(RID, 0),
        meas.evaluations_true.get(RID, 0),
        meas.evaluations_false.get(RID, 0)))
