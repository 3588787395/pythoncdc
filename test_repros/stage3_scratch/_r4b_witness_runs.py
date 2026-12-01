# -*- coding: utf-8 -*-
"""R4b: inspect run record structure + locate EXTENDED_ARG projection-true
evidence (which entry/run). Also dump v7 vs v8 for the same rule."""
import json, os

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(REPO)
SC = os.path.join('test_repros', 'stage3_scratch')
rec8 = json.load(open(os.path.join(SC, 'proof_records_stage3_b1_v8.json'), encoding='utf-8'))
RID = 'RULE-9b74da19b3e2'

runs = rec8['runs']
print('== run keys ==')
for k in runs:
    print(' ', k)

first_key = sorted(runs)[0]
r0 = runs[first_key]
print()
print('== structure of run %r ==' % first_key)
print(json.dumps(r0, ensure_ascii=False, default=str)[:3000])

# search all runs for 'EXTENDED_ARG' string
print()
print('== runs containing the literal EXTENDED_ARG ==')
for k, r in runs.items():
    s = json.dumps(r, ensure_ascii=False, default=str)
    if 'EXTENDED_ARG' in s:
        print('--', k)
        print(s[:3000])

# v7 comparison for the rule
rec7 = json.load(open(os.path.join(SC, 'proof_records_stage3_b1_v7.json'), encoding='utf-8'))
for tag, rec in (('v7', rec7), ('v8', rec8)):
    for r in rec.get('rules', []):
        if r.get('rule_id') == RID:
            mp = r.get('member_projection') or {}
            print()
            print('== %s %s ==' % (tag, RID))
            print('  status=%s symbol_observed=%s guard_only=%s' % (
                r.get('status'), r.get('symbol_observed'), r.get('guard_only')))
            print('  projection: evals_at_true_guard=%s true=%s false_at_true=%s pyc_runs_with_true=%s symbol_observed=%s' % (
                mp.get('evaluations_at_true_guard'), mp.get('true'),
                mp.get('false_at_true_guard'), mp.get('pyc_runs_with_true'),
                mp.get('symbol_observed')))
            pf = r.get('proof')
            if pf:
                print('  proof hash_input:', (pf.get('hash_input') or '')[:220])
            else:
                print('  proof: None')
