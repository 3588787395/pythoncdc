# -*- coding: utf-8 -*-
"""R4b probe10: LOAD_CLASSDEREF — official-style per-run measurement.

Hypothesis (from probe8/9 + rpc code facts): the symbol 'LOAD_CLASSDEREF'
can reach both rule anchors (v2:1121 _process_instruction / v2:3205-ish
_load_instr_to_ast) but ALWAYS after the rule resolved within its run:
every LOAD_CLASSDEREF lives in a class-body code object; both pipelines
reconstruct the enclosing class statement's setup (MAKE_FUNCTION → guard
FALSE; LOAD_CLOSURE → guard TRUE) strictly before the class body, so
run_resolved (rpc:956 skip / rpc:1027-1028 set) hides the class-body
evals before the symbol projection (rpc:1001-1010) can fire.

This probe replicates the official driver (begin_run/end_run per pyc,
both pipelines per run) and logs the ORDER of anchor evals vs
LOAD_CLASSDEREF anchor-function entries with the resolved-state at that
moment. If any LOAD_CLASSDEREF entry occurs unresolved → flip possible.
"""
import sys, os, marshal, struct, collections

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(REPO)
sys.path.insert(0, '.')
sys.path.insert(0, 'tools/completeness')

PYC_DIRS = ['test_repros/stage3_scratch/_r4b_probe8_pyc',
            'test_repros/stage3_scratch/_r4b_probe9_pyc']
RID = "RULE-b620fe7fb512"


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
    want = {RID}

    EVENTS = []   # ordered per-run event log
    _orig_evaluate = meas._evaluate

    def logged_evaluate(cand, frame, local_ns):
        if cand.rule_id not in want:
            _orig_evaluate(cand, frame, local_ns)
            return
        try:
            subject = repr(eval(cand.subject_compiled, frame.f_globals, local_ns))
        except BaseException as exc:
            subject = 'ERR:%s' % type(exc).__name__
        pre_t = meas.run_true.get(RID, 0)
        pre_f = meas.run_false.get(RID, 0)
        _orig_evaluate(cand, frame, local_ns)
        d_t = meas.run_true.get(RID, 0) - pre_t
        d_f = meas.run_false.get(RID, 0) - pre_f
        verdict = 'TRUE' if d_t else ('FALSE' if d_f else '?')
        EVENTS.append('eval line=%d subj=%s -> %s (resolved_before=%s t=%d f=%d)' % (
            cand.line, subject[:30], verdict,
            RID in meas.run_resolved, pre_t, pre_f))

    meas._evaluate = logged_evaluate

    from core.cfg import build_cfg
    from core.cfg.region_ast_generator import RegionASTGenerator
    from core.cfg import ast_generator_v2 as v2mod
    from core.cfg.ast_converter import CFGASTConverter
    from core.cfg.code_generator import CFGCodeGenerator
    from core.cfg.ast_generator_v2 import generate_ast_v2

    _orig_pi = v2mod.ExpressionReconstructor._process_instruction
    _orig_lita = v2mod.ExpressionReconstructor._load_instr_to_ast

    def wrapped_pi(self, instr):
        if instr.opname == 'LOAD_CLASSDEREF':
            EVENTS.append('LCD->_process_instruction(1121) caller=%s (resolved=%s t=%d f=%d)' % (
                sys._getframe(2).f_code.co_name,
                RID in meas.run_resolved,
                meas.run_true.get(RID, 0), meas.run_false.get(RID, 0)))
        return _orig_pi(self, instr)

    def wrapped_lita(self, instr):
        if instr.opname == 'LOAD_CLASSDEREF':
            EVENTS.append('LCD->_load_instr_to_ast(3206) caller=%s (resolved=%s t=%d f=%d)' % (
                sys._getframe(2).f_code.co_name,
                RID in meas.run_resolved,
                meas.run_true.get(RID, 0), meas.run_false.get(RID, 0)))
        return _orig_lita(self, instr)

    v2mod.ExpressionReconstructor._process_instruction = wrapped_pi
    v2mod.ExpressionReconstructor._load_instr_to_ast = wrapped_lita

    def _run_region(code):
        gen = RegionASTGenerator(build_cfg(code))
        astree = gen.generate()
        node = CFGASTConverter().convert(astree)
        return CFGCodeGenerator().generate(node)

    def _run_v2(code):
        astree = generate_ast_v2(build_cfg(code))
        node = CFGASTConverter().convert(astree)
        return CFGCodeGenerator().generate(node)

    pycs = []
    for d in PYC_DIRS:
        pycs += sorted(os.path.join(d, f) for f in os.listdir(d)
                       if f.endswith('.pyc'))

    projection_true_total = 0
    for pyc in pycs:
        with open(pyc, 'rb') as fh:
            code = marshal.loads(fh.read()[16:])
        for tag, fn in (('region', _run_region), ('v2', _run_v2)):
            EVENTS.append('--- RUN %s [%s] ---' % (os.path.basename(pyc), tag))
            meas.begin_run(pyc)
            try:
                sys.settrace(meas.global_trace)
                try:
                    out = fn(code)
                finally:
                    sys.settrace(None)
            except BaseException as exc:
                EVENTS.append('EXC %r' % exc)
            meas.end_run()
            # summarize
            lcd_entries = [e for e in EVENTS if e.startswith('LCD->')]
            unresolved = [e for e in lcd_entries if 'resolved=False' in e]
            print('%s [%s]: LCD anchor entries=%d unresolved=%d proj_true=%d' % (
                os.path.basename(pyc), tag, len(lcd_entries), len(unresolved),
                meas.projection_true.get(RID, 0)))
            for e in EVENTS[1:]:
                if e.startswith('LCD->') or 'subj=' in e:
                    print('   ', e)
            EVENTS = []
        projection_true_total = meas.projection_true.get(RID, 0)

    print()
    print('FINAL: evaluations_true=%d evaluations_false=%d projection_true=%d' % (
        meas.evaluations_true.get(RID, 0),
        meas.evaluations_false.get(RID, 0),
        meas.projection_true.get(RID, 0)))


if __name__ == '__main__':
    run()
