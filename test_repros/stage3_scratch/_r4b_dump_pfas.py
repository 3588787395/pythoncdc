# -*- coding: utf-8 -*-
"""Dump every R4b-pfas rule anchor with source context (predicate + guard).

Usage: D:/Python/python.exe -X utf8 test_repros/stage3_scratch/_r4b_dump_pfas.py [rule_id]
"""
import sys, os, collections

sys.path.insert(0, '.')
sys.path.insert(0, 'tools/completeness')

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

RULES = {
    "RULE-4773744d80c4": "<lambda>",
    "RULE-d46e58a97d98": "Iter",
    "RULE-bed4750b4e4e": "SETUP_ANNOTATIONS?",  # prefix guess, filtered below
    "RULE-1dc9e2f90312": "Slice?",
    "RULE-097f2c50ba6b": "UNARY_INVERT",
    "RULE-0453cb2c0000": "YieldFrom?",
    "RULE-938087af0000": "__NESTED_FUNC__?",
    "RULE-4743f0da0000": "_b113_stop_ops?",
    "RULE-e4932ccf0000": "_b68_machinery?",
    "RULE-aca0cb9d0000": "_kop_names?",
    "RULE-d0e49b290000": "_TRUE_POLARITY_COND_JUMP_OPS?",
    "RULE-1ebd3fdc0000": "_pre_store_ops?",
}

# match candidates to rules present in universe
uni_rules = {r.get("rule_id"): r for r in UNIVERSE.get("rules") or []}
by_prefix = collections.defaultdict(list)
for rid in uni_rules:
    by_prefix[rid[5:13]].append(rid)

WANT = ["4773744d", "d46e58a9", "bed4750b", "1dc9e2f9", "097f2c50",
        "0453cb2c", "938087af", "4743f0da", "e4932ccf", "aca0cb9d",
        "d0e49b29", "1ebd3fdc"]

rule_ids = []
for p in WANT:
    matches = by_prefix.get(p) or []
    for rid in matches:
        rule_ids.append(rid)
        print('# rule %s symbol=%r status=%s' % (
            rid, uni_rules[rid].get('symbol'), uni_rules[rid].get('status')))

if len(sys.argv) > 1:
    rule_ids = [sys.argv[1]]

want_set = set(rule_ids)
rule_cands = [c for c in candidates if c.rule_id in want_set]
cands_by_rule = collections.defaultdict(list)
for c in rule_cands:
    cands_by_rule[c.rule_id].append(c)

for rid in rule_ids:
    cands = cands_by_rule.get(rid) or []
    sym = uni_rules.get(rid, {}).get('symbol')
    print()
    print('=' * 100)
    print('RULE %s  symbol=%r  located_candidates=%d at %d lines' % (
        rid, sym, len(cands), len({(c.file, c.line) for c in cands})))
    print('=' * 100)
    for c in sorted(cands, key=lambda c: (c.file, c.line)):
        print('-' * 100)
        print('%s:%d  guard=%r' % (c.file, c.line, c.expr_src[:100]))
        try:
            src = open(c.file, encoding='utf-8').read().splitlines()
        except OSError as exc:
            print('  (cannot read: %s)' % exc)
            continue
        lo, hi = max(1, c.line - 16), min(len(src), c.line + 5)
        for i in range(lo, hi + 1):
            mark = '>>' if i == c.line else '  '
            print('%s %5d  %s' % (mark, i, src[i - 1][:150]))
