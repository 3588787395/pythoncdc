# -*- coding: utf-8 -*-
"""R4b: (1) EXTENDED_ARG RULE-9b74da19b3e2 witness RUN provenance from v8
proof records (which pyc run provides the projection-true observation);
(2) open inventory by open_reason from the rules list."""
import json, os, sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(REPO)
SC = os.path.join('test_repros', 'stage3_scratch')
rec = json.load(open(os.path.join(SC, 'proof_records_stage3_b1_v8.json'), encoding='utf-8'))

RID = 'RULE-9b74da19b3e2'

runs = rec.get('runs')
print('== runs container ==')
print(type(runs), len(runs) if hasattr(runs, '__len__') else '')

# runs may be dict pyc->data or list
items = runs.items() if isinstance(runs, dict) else enumerate(runs)
hits = []
for key, r in items:
    s = json.dumps(r, ensure_ascii=False, default=str)
    if RID in s:
        hits.append((key, r))
print('runs mentioning %s: %d' % (RID, len(hits)))
for key, r in hits[:5]:
    print()
    print('-- run key:', key)
    print(json.dumps(r, ensure_ascii=False, default=str)[:2500])

# open inventory from rules list
print()
print('== open inventory (rules list) ==')
rules = rec.get('rules') or []
print('rules:', len(rules))
by_reason = {}
for r in rules:
    if isinstance(r, dict) and r.get('status') == 'open':
        reason = r.get('open_reason') or (r.get('state') or {}).get('open_reason') or '?'
        name = r.get('symbol') or r.get('pattern') or ''
        rid = r.get('rule_id')
        by_reason.setdefault(reason, []).append('%s %s' % (rid, name[:60]))
for reason in sorted(by_reason):
    print('[%s] %d' % (reason, len(by_reason[reason])))
    for line in by_reason[reason]:
        print('   ', line)
