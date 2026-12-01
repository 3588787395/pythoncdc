# -*- coding: utf-8 -*-
"""R4b: v8 terminal states for all 16 R4B targets (+ CACHE) — final report data."""
import json, os

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(REPO)
rec = json.load(open(os.path.join('test_repros', 'stage3_scratch', 'proof_records_stage3_b1_v8.json'), encoding='utf-8'))

TARGETS = {
    'RULE-4773744d80c4': '<lambda>',
    'RULE-d46e58a97d98': 'Iter',
    'RULE-bed4750b6923': 'SETUP_ANNOTATIONS',
    'RULE-1dc9e2f98754': 'Slice',
    'RULE-097f2c50ba6b': 'UNARY_INVERT',
    'RULE-0453cb2cf048': 'YieldFrom',
    'RULE-938087af729e': '__NESTED_FUNC__',
    'RULE-4743f0da62f0': '_b113_stop_ops',
    'RULE-e4932ccfc508': '_b68_machinery',
    'RULE-aca0cb9d01d5': '_kop_names',
    'RULE-d0e49b29cc07': '_TRUE_POLARITY',
    'RULE-1ebd3fdc3786': '_pre_store_ops',
    'RULE-9b74da19b3e2': 'EXTENDED_ARG',
    'RULE-b620fe7fb512': 'LOAD_CLASSDEREF',
    'RULE-014265ded990': 'GenExpr',
    'RULE-bfbc22d0d1e3': 'Lambda',
    'RULE-87685c80e83d': 'CACHE (optional)',
}

for r in rec.get('rules', []):
    rid = r.get('rule_id')
    if rid not in TARGETS:
        continue
    mp = r.get('member_projection') or {}
    print('%-18s %-22s status=%-6s so=%-5s guard_only=%-5s proj_t=%-4s proj_f=%-4s reason=%s' % (
        TARGETS[rid], rid, r.get('status'), r.get('symbol_observed'),
        r.get('guard_only'), mp.get('true'), mp.get('false_at_true_guard'),
        r.get('open_reason') or '-'))
