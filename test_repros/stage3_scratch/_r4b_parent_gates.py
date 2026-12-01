# -*- coding: utf-8 -*-
"""R4B parent-side lead gates (lead agent; independent re-verification).

Re-verifies r4-builder's v8 delivery from primary artifacts only:
  v7/v8 official proof records, v7/v8 jspace, v8 manifest, build report,
  committed corpus pycs.  External checks done outside this script:
  - official judge re-run by parent (_r4b_parent_records.json) ==
    official v8 records (compare_b1: 0/0/0, _r4b_compare_official_vs_parent.json)
  - frozen pytest seven-suite: "2 failed, 282 passed, 2 xpassed" exact
  - corpus pyc semantic identity: pyc bytecode == compile(source) for all 10

usage: python -X utf8 test_repros/stage3_scratch/_r4b_parent_gates.py
"""
import json
import hashlib
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(BASE))


def P(rel):
    return os.path.join(ROOT, rel.replace('/', os.sep))


def load(rel):
    with open(P(rel), encoding='utf-8-sig') as fh:
        return json.load(fh)


fails = []


def check(name, cond, detail=''):
    print('[%s] %s %s' % ('PASS' if cond else 'FAIL', name, detail))
    if not cond:
        fails.append(name)


v7 = load('test_repros/stage3_scratch/proof_records_stage3_b1_v7.json')
v8 = load('test_repros/stage3_scratch/proof_records_stage3_b1_v8.json')
j7 = load('test_repros/stage3_scratch/judgment_space_stage3_b1_v7.json')
j8 = load('test_repros/stage3_scratch/judgment_space_stage3_b1_v8.json')
mf8 = load('test_repros/stage3_scratch/judgment_manifest_v8.json')
rep = load('test_repros/stage3_scratch/_r4b_build_report.json')

R7 = {r['rule_id']: r for r in v7['rules']}
R8 = {r['rule_id']: r for r in v8['rules']}

print('== 1. counts ==')
c = v8['counts']
check('counts 264/216/48',
      (c['total_rules'], c['proved'], c['open']) == (264, 216, 48),
      '%s/%s/%s' % (c['total_rules'], c['proved'], c['open']))
check('open_reasons exact',
      c['open_reasons'] == {'guard_only_symbol_not_observed': 4,
                            'negative_witness_missing': 1,
                            'no_occurrence_in_J': 40,
                            'predicate_false_at_site': 3},
      json.dumps(c['open_reasons'], sort_keys=True))
check('strict 209 + exempt 7',
      c['proved_strict'] == 209 and c['proved_structural_negative_exemption'] == 7)
check('exemption list exact',
      c['structural_negative_exemptions'] == [
          'RULE-ed5bec7d7a05', 'RULE-a310f7ea600b', 'RULE-e7701666d7b5',
          'RULE-2b6f0dcd703d', 'RULE-ab1d4cc5ec5e', 'RULE-572fd2eb12b9',
          'RULE-e255ab564575'])
check('rules_with_symbol_observed==216', c['rules_with_symbol_observed'] == 216)

print('== 2. hygiene ==')
h8, h7 = v8['runs'], v7['runs']
check('parse_errors empty', h8['parse_errors'] == {})
check('run_failures empty', h8['run_failures'] == {})
KNOWN = sorted(['test_repros/round13_b1/n23_attr_store.pyc',
                'test_repros/round2/m06_module_loops.pyc',
                'test_repros/round2/m08_module_stmts.pyc'])
check('partial == known-3', sorted(h8['partial_run_failures']) == KNOWN,
      str(sorted(h8['partial_run_failures'])))
check('partial identical v7', sorted(h8['partial_run_failures']) == sorted(h7['partial_run_failures']))
check('v7 parse/run_failures empty', h7['parse_errors'] == {} and h7['run_failures'] == {})
check('distinct_pyc_runs 207', h8['distinct_pyc_runs'] == 207 and h7['distinct_pyc_runs'] == 197)

print('== 3. canaries ==')
for sym in ('RETURN_VALUE', 'RESUME', 'LOAD_CONST'):
    r7 = [x for x in v7['rules'] if x['symbol'] == sym][0]
    r8 = [x for x in v8['rules'] if x['symbol'] == sym][0]
    fo7 = r7['measurement']['pyc_runs_false_only']
    fo8 = r8['measurement']['pyc_runs_false_only']
    wt7 = r7['measurement']['pyc_runs_with_true']
    wt8 = r8['measurement']['pyc_runs_with_true']
    check('%s proved->proved fo=0' % sym,
          r7['status'] == 'proved' and r8['status'] == 'proved' and fo7 == 0 and fo8 == 0,
          'fo %d->%d with_true %d->%d' % (fo7, fo8, wt7, wt8))
    check('%s with_true monotone' % sym, wt8 >= wt7)

print('== 4. monotonicity (264 rules, six fields non-decreasing) ==')
FIELDS = ['predicate_evaluations', 'true_evaluations', 'false_evaluations',
          'pyc_runs_false_only', 'pyc_runs_reaching_site', 'pyc_runs_with_true']
viol = []
for rid in sorted(R8):
    if rid not in R7:
        viol.append((rid, 'missing-in-v7'))
        continue
    m7, m8 = R7[rid]['measurement'], R8[rid]['measurement']
    for f in FIELDS:
        if m8[f] < m7[f]:
            viol.append((rid, f, m7[f], m8[f]))
check('monotonicity 0 violations', not viol, str(viol[:5]))

print('== 5. witness stability ==')
P7 = {rid for rid, r in R7.items() if r['status'] == 'proved'}
P8 = {rid for rid, r in R8.items() if r['status'] == 'proved'}
O7 = {rid for rid, r in R7.items() if r['status'] == 'open'}
O8 = {rid for rid, r in R8.items() if r['status'] == 'open'}
check('proved 207->216', len(P7) == 207 and len(P8) == 216,
      '%d->%d' % (len(P7), len(P8)))
lost = P7 - P8
newly = P8 - P7
check('lost = 0', not lost, str(sorted(lost)))
check('newly = 9', len(newly) == 9, str(sorted(newly)))
check('open 57->48', len(O7) == 57 and len(O8) == 48, '%d->%d' % (len(O7), len(O8)))
check('open set = v7 open - 9 newly', O8 == O7 - newly)
drift = []
for rid in sorted(P7 & P8):
    w7, w8 = R7[rid].get('witnesses') or {}, R8[rid].get('witnesses') or {}
    if (w7.get('positive') or []) != (w8.get('positive') or []):
        drift.append((rid, 'positive', w7.get('positive'), w8.get('positive')))
    if (w7.get('negative') or []) != (w8.get('negative') or []):
        drift.append((rid, 'negative', w7.get('negative'), w8.get('negative')))
check('common-207 witness drift = 0', not drift, str(drift[:4]))

print('== 6. newly proved 9 detail ==')
NEW_EXPECT = {
    'RULE-9b74da19b3e2': ('EXTENDED_ARG', 'JS-B1-R4B01'),
    'RULE-bed4750b6923': ('SETUP_ANNOTATIONS', 'JS-B1-R4B02'),
    'RULE-1dc9e2f98754': ('Slice', 'JS-B1-R4B03'),
    'RULE-097f2c50ba6b': ('UNARY_INVERT', 'JS-B1-R4B04'),
    'RULE-938087af729e': ('__NESTED_FUNC__', 'JS-B1-R4B05'),
    'RULE-aca0cb9d01d5': ('_kop_names', 'JS-B1-R4B06'),
    'RULE-1ebd3fdc3786': ('_pre_store_ops', 'JS-B1-R4B07'),
    'RULE-d0e49b29cc07': ('_TRUE_POLARITY_COND_JUMP_OPS', 'JS-B1-R4B08'),
    'RULE-e4932ccfc508': ('_b68_machinery', 'JS-B1-R4B09'),
}
check('newly ids exact', newly == set(NEW_EXPECT), str(sorted(newly ^ set(NEW_EXPECT))))
for rid, (sym, posw) in sorted(NEW_EXPECT.items()):
    r = R8[rid]
    w = r.get('witnesses') or {}
    # EXTENDED_ARG keeps its v7 site-owner positive witness (JS-AUGASSIGN-021);
    # the new corpus entry (JS-B1-R4B01) is the so=True OBSERVING run, pinned in 7b.
    pos = ['JS-AUGASSIGN-021'] if sym == 'EXTENDED_ARG' else [posw]
    ok = (r['symbol'] == sym and r['status'] == 'proved'
          and r['symbol_observed'] is True
          and r['measurement']['true_evaluations'] >= 1
          and (w.get('positive') or []) == pos
          and bool(w.get('negative')))
    check('newly %s %s' % (sym, rid), ok,
          'so=%s t=%d pos=%s neg=%s' % (r['symbol_observed'],
                                        r['measurement']['true_evaluations'],
                                        w.get('positive'), w.get('negative')))

print('== 7. EXTENDED_ARG member evidence ==')
e7, e8 = R7['RULE-9b74da19b3e2'], R8['RULE-9b74da19b3e2']
mp7, mp8 = e7['member_projection'], e8['member_projection']
print('  v7 member_projection:', json.dumps({k: mp7[k] for k in
      ('evaluations_at_true_guard', 'true', 'false_at_true_guard', 'pyc_runs_with_true')}))
print('  v8 member_projection:', json.dumps({k: mp8[k] for k in
      ('evaluations_at_true_guard', 'true', 'false_at_true_guard', 'pyc_runs_with_true')}))
check('v7 member_projection 192/0/192/0',
      (mp7['evaluations_at_true_guard'], mp7['true'], mp7['false_at_true_guard'],
       mp7['pyc_runs_with_true']) == (192, 0, 192, 0))
check('v8 member_projection 201/1/200/1',
      (mp8['evaluations_at_true_guard'], mp8['true'], mp8['false_at_true_guard'],
       mp8['pyc_runs_with_true']) == (201, 1, 200, 1))
we = e8['witness_evidence']['positive']
check('witness site rag:69525@36',
      we.get('line') == 69525 and we.get('bytecode_offset') == 36
      and we.get('code_object') == '_rag_is_pure_exception_protocol_block')
check('EXTENDED_ARG witnesses pos/neg',
      (e8['witnesses']['positive'], e8['witnesses']['negative']) ==
      (['JS-AUGASSIGN-021'], ['JS-AUGASSIGN-006']))

print('== 7b. EXTENDED_ARG observing-run pin (all v8 pycs) ==')
import marshal
import dis
import types

paths = set()
for e in j8['entries']:
    p = e.get('pyc') or e.get('pyc_path') or e.get('py')
    if p:
        paths.add(p)
check('distinct pyc paths == 207', len(paths) == 207, str(len(paths)))


def ext_count(codeobj, seen):
    if id(codeobj) in seen:
        return 0
    seen.add(id(codeobj))
    n = sum(1 for i in dis.get_instructions(codeobj)
            if i.opname == 'EXTENDED_ARG')
    for cst in codeobj.co_consts:
        if isinstance(cst, types.CodeType):
            n += ext_count(cst, seen)
    return n


holders = {}
for p in sorted(paths):
    with open(P(p), 'rb') as fh:
        data = fh.read()
    n = ext_count(marshal.loads(data[16:]), set())
    if n:
        holders[p] = n
new_pcs = {e['pyc'] for e in rep['pycs']}
holders_new = {p: n for p, n in holders.items() if p in new_pcs}
print('  EXTENDED_ARG holders among the 10 NEW pycs:', holders_new)
print('  (older corpus pycs also contain EXTENDED_ARG instructions — e.g.')
print('   n06_bigfunc_extended_arg=135, site-packages trade_live_broker=164 — but v7')
print('   member_projection true=0/pyc_runs_with_true=0 proves none was ever projected')
print('   before rule resolution; operative mechanism = resolution-before-projection,')
print('   broken by the p07j scan-order construction, not by instruction absence)')
check('sole NEW-pyc EXTENDED_ARG holder is r4b_extarg_flip.pyc',
      set(holders_new) == {'test_repros/round13_b1/r4b_extarg_flip.pyc'}
      and holders_new.get('test_repros/round13_b1/r4b_extarg_flip.pyc', 0) >= 1)
check('v7 member true=0 -> observing run must be a new-pyc run',
      mp7['true'] == 0 and mp7['pyc_runs_with_true'] == 0)
check('observing run pinned = JS-B1-R4B01 (r4b_extarg_flip.pyc)',
      set(holders_new) == {'test_repros/round13_b1/r4b_extarg_flip.pyc'}
      and mp8['pyc_runs_with_true'] == 1)

print('== 8. terminal opens (8) ==')
TERMINALS = {
    'RULE-014265ded990': ('GenExpr', 'guard_only_symbol_not_observed'),
    'RULE-b620fe7fb512': ('LOAD_CLASSDEREF', 'guard_only_symbol_not_observed'),
    'RULE-bfbc22d0d1e3': ('Lambda', 'guard_only_symbol_not_observed'),
    'RULE-0453cb2cf048': ('YieldFrom', 'guard_only_symbol_not_observed'),
    'RULE-87685c80e83d': ('CACHE', 'negative_witness_missing'),
    'RULE-4773744d80c4': ('<lambda>', 'predicate_false_at_site'),
    'RULE-d46e58a97d98': ('Iter', 'predicate_false_at_site'),
    'RULE-4743f0da62f0': ('_b113_stop_ops', 'predicate_false_at_site'),
}
def codes(r):
    return {x['code'] if isinstance(x, dict) else x
            for x in (r.get('reasons') or [])}


NOOCC7 = {rid for rid, r in R7.items() if 'no_occurrence_in_J' in codes(r)}
NOOCC8 = {rid for rid, r in R8.items() if 'no_occurrence_in_J' in codes(r)}
check('no_occ 40 unchanged', NOOCC7 == NOOCC8 and len(NOOCC8) == 40,
      '%d->%d' % (len(NOOCC7), len(NOOCC8)))
for rid, (sym, reason) in sorted(TERMINALS.items(), key=lambda kv: kv[1][0]):
    r = R8[rid]
    rcodes = codes(r)
    ok = (r['symbol'] == sym and r['status'] == 'open' and reason in rcodes)
    mp = r.get('member_projection') or {}
    print('  %-16s %-22s open codes=%s so=%s guard_only=%s' %
          (sym, rid, sorted(rcodes), r.get('symbol_observed'), r.get('guard_only')))
    check('terminal %s' % sym, ok, 'codes=%s' % sorted(rcodes))

print('== 9. jspace v8 ==')
E7 = {e['id'] for e in j7['entries']}
E8 = {e['id'] for e in j8['entries']}
NEWJ = E8 - E7
check('entries 1622->1632', len(E7) == 1622 and len(E8) == 1632,
      '%d->%d' % (len(E7), len(E8)))
check('v7 ids subset of v8', E7 <= E8)
check('new entries exactly R4B01..10',
      NEWJ == {'JS-B1-R4B%02d' % i for i in range(1, 11)}, str(sorted(NEWJ)))
byid = {e['id']: e for e in j8['entries']}
repmap = {e['entry']: e for e in rep['pycs']}
ok = True
for i in range(1, 11):
    eid = 'JS-B1-R4B%02d' % i
    ent, rp = byid[eid], repmap[eid]
    h = hashlib.sha256(open(P(rp['pyc']), 'rb').read()).hexdigest()
    match = (ent.get('pyc') == rp['pyc'] and h == rp['pyc_sha256'])
    ok = ok and match
    print('  %s %s sha16=%s %s' % (eid, rp['pyc'], rp['pyc_sha16'],
                                   'MATCH' if match else 'MISMATCH'))
check('10 corpus pyc sha256 vs build report', ok)

print('== 10. manifest v8 ==')
print('  manifest keys:', sorted(k for k in mf8 if not isinstance(mf8[k], (list, dict))))
check('manifest total_rules 344', mf8.get('total_rules') == 344, str(mf8.get('total_rules')))
check('manifest version 1.0.0', mf8.get('version') == '1.0.0', str(mf8.get('version')))
usha = mf8.get('universe_sha256') or ''
check('manifest universe_sha256[:16]==53df98e5d0fc8198',
      usha[:16] == '53df98e5d0fc8198', usha)
mf7p = P('test_repros/stage3_scratch/judgment_manifest_v7.json')
if os.path.exists(mf7p):
    with open(mf7p, encoding='utf-8-sig') as fh:
        mf7 = json.load(fh)
    check('manifest universe same as v7', mf7.get('universe_sha256') == usha)
else:
    print('  (v7 manifest not at stage3_scratch; skipping cross-check)')

print('== 11. G4 rehearsal unchanged ==')
g4 = v8['g4_check_rehearsal']
print('  g4:', json.dumps({k: g4[k] for k in g4 if k in
      ('status', 'empty_cov', 'reason', 'proved', 'ready', 'not_ready')}))
check('G4 FAIL empty_cov 82', g4.get('empty_cov') == 82 and
      (g4.get('status') == 'FAIL' or g4.get('g4') == 'FAIL'))

print()
print('PARENT GATES RESULT:', 'ALL PASS' if not fails else 'FAILURES: %s' % fails)
sys.exit(0 if not fails else 1)
