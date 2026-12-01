# -*- coding: utf-8 -*-
"""R4b final extractions:
1. EXTENDED_ARG RULE-9b74da19b3e2 witness provenance from v8 proof records
   (which entry/run provides the so=True member observation).
2. CACHE RULE-87685c80e83d v8 state.
3. Open inventory by open_reason (48 opens).
4. Cross-process sha16 re-verification of the 10 r4b corpus pycs
   (fresh compile in this process vs recorded values).
"""
import hashlib, json, marshal, os, struct, sys, importlib.util

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(REPO)

SC = os.path.join('test_repros', 'stage3_scratch')
rec = json.load(open(os.path.join(SC, 'proof_records_stage3_b1_v8.json'), encoding='utf-8'))

print('== proof_records top-level keys ==')
print(sorted(rec.keys()) if isinstance(rec, dict) else type(rec))

def find_rule_records(obj, want_ids):
    """Recursively collect dicts whose 'rule_id' (or 'id') is in want_ids."""
    out = {}
    def walk(o):
        if isinstance(o, dict):
            rid = o.get('rule_id') or o.get('id')
            if rid in want_ids:
                out.setdefault(rid, []).append(o)
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(obj)
    return out

want = {'RULE-9b74da19b3e2', 'RULE-87685c80e83d'}
found = find_rule_records(rec, want)
for rid, lst in found.items():
    print()
    print('== %s: %d record(s) ==' % (rid, len(lst)))
    for r in lst[:3]:
        s = json.dumps(r, ensure_ascii=False, default=str)
        print(s[:3000])

# Open inventory
print()
print('== open inventory ==')
rules = rec.get('rules') or rec.get('rule_states') or {}
if isinstance(rules, dict):
    opens = {}
    for rid, st in rules.items():
        if isinstance(st, dict) and st.get('status') == 'open':
            opens.setdefault(st.get('open_reason', '?'), []).append(
                (rid, st.get('rule_name') or st.get('name')))
    for reason, lst in sorted(opens.items()):
        print('[%s] %d' % (reason, len(lst)))
        for rid, name in lst:
            print('   ', rid, name)
else:
    print('rules container type:', type(rules))

# Cross-process sha16 re-verification
print()
print('== cross-process sha16 re-verification (10 corpus pycs) ==')
RECORDED = {
    'r4b_extarg_flip.py': '85545c0065e9b029',
    'r4b_setupann_flip.py': 'c71ae0dba8c6d579',
    'r4b_slice_flip.py': '3e65a84d26e075ea',
    'r4b_invert_flip.py': 'fb9ef281f3bb35d4',
    'r4b_nested_func_flip.py': 'b91ceeddde21af0f',
    'r4b_kop_flip.py': '11237b9e2e8a9deb',
    'r4b_pre_store_flip.py': '0b4293fc8fd8d3cf',
    'r4b_truepol_flip.py': 'aa3a7cd208e33e9f',
    'r4b_b68_flip.py': 'bd1726de8d95d2c9',
    'r4b_yieldfrom_flip.py': '8c48d28506c022c4',
}
magic = importlib.util.MAGIC_NUMBER
ok = True
for src_name, recorded in sorted(RECORDED.items()):
    src_path = os.path.join('test_repros', 'round13_b1', src_name)
    src = open(src_path, encoding='utf-8').read()
    code1 = compile(src, src_path, 'exec')
    code2 = compile(src, src_path, 'exec')
    p1 = magic + struct.pack('<III', 0, 0, len(src)) + marshal.dumps(code1)
    p2 = magic + struct.pack('<III', 0, 0, len(src)) + marshal.dumps(code2)
    h1 = hashlib.sha256(p1).hexdigest()[:16]
    h2 = hashlib.sha256(p2).hexdigest()[:16]
    match = (h1 == recorded == h2)
    ok = ok and match
    print('%-28s fresh=%s double=%s recorded=%s -> %s' % (
        src_name, h1, h2, recorded, 'MATCH' if match else 'MISMATCH'))
print('ALL MATCH' if ok else 'FAILURES PRESENT')
