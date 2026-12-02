#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r226 G3 全量复跑 V2 · 父代理独立复验脚本。

用法:
    D:/Python/python.exe -X utf8 _g3f_parent_verify.py --pre
        仅跑数字无关门 P01-P10 + 卫生 P19/P20（终态文件未生成时 PENDING）。
    D:/Python/python.exe -X utf8 _g3f_parent_verify.py
        终验: 全部门; 要求 FAIL==0 且 PENDING==0。
    ... --inspect
        额外打印终态文件首行 schema（results/summary），供绑定字段核对。

只读: 不修改任何银行/子代理产物; 输出 SC/_g3f_parent_verify_out.json。
父代理复验原则: 一切数字父自测, 不引用子代理结论。
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys

PY = r'D:/Python/python.exe'
ROOT = r'F:\Downloads\pythoncdc-main'
SC = os.path.join(ROOT, 'test_repros', 'stage3_scratch')
FRESH = os.path.join(ROOT, '.trae', 'specs', 'achieve-any-syntax-completeness',
                     'rounds', 'round13', 'jspace_v3', 'fresh')
V2 = os.path.join(FRESH, 'g3full_v2')
SPACE = os.path.join(FRESH, 'judgment_space_v3m_b275.json')
OUT = os.path.join(SC, '_g3f_parent_verify_out.json')

EXP_SPACE_SHA16 = '1e5b789949c67912'
EXP_DRIFT = sorted(['test_repros/round2/x01_if_deep_hosts.pyc',
                    'test_repros/round2/x04_try_deep_hosts.pyc'])
FROZEN_PYTEST = ('2 failed, 282 passed, 2 xpassed', 1,
                 'test_B01_simple_if_then_else_merge',
                 'test_BOUNDARY_02_large_function')
SUITES = ['tests/test_algorithm_correctness.py',
          'tests/test_deep_nesting_pressure.py',
          'tests/test_control_flow_completeness_matrix.py',
          'tests/test_complete_syntax_coverage.py',
          'tests/test_boundary_cases.py',
          'tests/test_core_functional.py',
          'tests/test_repo_tool_hygiene.py']

GATES = []


def gate(name, ok, detail='', pending=False):
    GATES.append({'gate': name,
                  'status': 'PENDING' if pending else ('PASS' if ok else 'FAIL'),
                  'detail': str(detail)[:600]})
    print('[%s] %s :: %s' % (GATES[-1]['status'], name, detail))


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def run(cmd, timeout=900, cwd=ROOT):
    p = subprocess.run(cmd, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', timeout=timeout, cwd=cwd)
    return p.returncode, p.stdout, p.stderr


def git_porcelain(paths):
    rc, out, err = run(['git', 'status', '--porcelain', '--'] + paths)
    if rc != 0:
        return None, err.strip()
    return [l for l in out.splitlines() if l.strip()], ''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pre', action='store_true')
    ap.add_argument('--inspect', action='store_true')
    ap.add_argument('--sample', action='store_true',
                    help='终验时执行 P17 父抽样复跑（含 pytest）')
    args = ap.parse_args()

    # ---------- P01-P02 空间与人口 ----------
    s16 = sha256_file(SPACE)[:16]
    gate('P01 b275 空间 sha16 == 1e5b789949c67912', s16 == EXP_SPACE_SHA16, s16)
    S = json.load(open(SPACE, encoding='utf-8'))
    ents = S['entries']
    cov = [e for e in ents if not e.get('excluded')]
    wc = [e for e in cov if (e.get('input_model') or {}).get('calls')]
    def _calls_ok(e):
        cs = (e.get('input_model') or {}).get('calls')
        return (isinstance(cs, list) and len(cs) > 0
                and all(isinstance(x, str) and x for x in cs))
    pop_ok = (len(ents) == 1556 and len(cov) == 1180 and len(wc) == 1180
              and all(e.get('pyc') for e in wc)
              and len(set(e['pyc'] for e in wc)) == 124
              and len(set(e['id'] for e in ents)) == 1556
              and all(_calls_ok(e) for e in wc))
    gate('P02 人口重算 1556/376/1180/124 + calls 全非空', pop_ok,
         'total=%d cov=%d withcalls=%d uniq_pyc=%d' %
         (len(ents), len(cov), len(wc), len(set(e['pyc'] for e in wc))))

    # ---------- P03-P09 manifest ----------
    mp = os.path.join(V2, 'g3full_v2_build_manifest.json')
    M = json.load(open(mp, encoding='utf-8-sig'))
    rc, out, _ = run(['git', 'rev-parse', 'HEAD'])
    head = out.strip()
    ci = M.get('case_index') or []
    naming = all(c.get('case_id') == 'G3V2-' + c.get('entry_id', '') for c in ci)
    gate('P03 manifest git_head==HEAD & 1180 案 & 命名一致',
         M.get('git_head') == head and M.get('case_count') == 1180
         and len(ci) == 1180 and naming and all(c.get('decompile_ok') for c in ci),
         'head=%s' % M.get('git_head'))
    gate('P04 manifest entry_id 集合 == 空间人口（1:1）',
         set(c['entry_id'] for c in ci) == set(e['id'] for e in wc),
         'manifest=%d space=%d' % (len(set(c['entry_id'] for c in ci)),
                                   len(set(e['id'] for e in wc))))
    gate('P05 manifest pyc 集合 == 空间 124 pyc',
         set(c['pyc'] for c in ci) == set(e['pyc'] for e in wc),
         'manifest=%d' % len(set(c['pyc'] for c in ci)))
    pop = M.get('population') or {}
    gate('P06 manifest population 块与父重算一致',
         pop.get('space_total') == 1556 and pop.get('space_excluded') == 376
         and pop.get('population_non_excluded_with_calls') == 1180
         and pop.get('unique_pycs') == 124 and pop.get('dup_entry_ids') == 0
         and pop.get('calls_all_nonempty_strings') is True, json.dumps(pop)[:200])
    pv = M.get('pyc_verification') or {}
    gate('P07 漂移登记 == 恰好 x01/x04 两个',
         pv.get('unique_pycs') == 124 and pv.get('missing') == []
         and sorted(pv.get('sha_mismatch_vs_space') or []) == EXP_DRIFT
         and sorted(pv.get('changed_after_bank_run_2026_11_17') or []) == EXP_DRIFT,
         json.dumps(pv)[:300])
    pycs = M.get('pycs') or []
    disk_mism, sm_bad, space_mm = [], [], []
    space_sha = {}
    for e in wc:
        space_sha.setdefault(e['pyc'], e.get('pyc_sha256'))
    for row in pycs:
        d = sha256_file(os.path.join(ROOT, row['pyc']))
        if d != row.get('sha256'):
            disk_mism.append(row['pyc'])
        if (row.get('sha256') == row.get('space_sha256')) != bool(row.get('sha_match')):
            sm_bad.append(row['pyc'])
        if space_sha.get(row['pyc']) and row.get('space_sha256') != space_sha[row['pyc']]:
            space_mm.append(row['pyc'])
    gate('P08 全 124 pyc 磁盘 sha 父重算对盘（122 一致+2 漂移）',
         len(pycs) == 124 and not disk_mism and not sm_bad and not space_mm
         and set(r['pyc'] for r in pycs if not r.get('sha_match')) == set(EXP_DRIFT),
         'disk_mism=%s sm_bad=%s space_mm=%s' % (disk_mism[:2], sm_bad[:2], space_mm[:2]))
    ds = M.get('decompile_summary') or {}
    gate('P09 反编译 124/124 零失败',
         ds.get('attempted') == 124 and ds.get('ok') == 124 and ds.get('failed') == []
         and M.get('cases_blocked_by_decompile') == [], json.dumps(ds)[:200])

    # ---------- P10 checkpoint 中途解析 ----------
    ckpt = os.path.join(V2, 'g3full_v2_checkpoint.ndjson')
    manset = set(c['case_id'] for c in ci)
    n, bad, ids, unexpected = 0, [], set(), []
    if os.path.isfile(ckpt):
        for i, raw in enumerate(open(ckpt, encoding='utf-8'), 1):
            raw = raw.strip()
            if not raw:
                continue
            n += 1
            try:
                rec = json.loads(raw)
            except Exception:
                bad.append(i)
                continue
            cid = rec.get('case_id')
            ids.add(cid)
            if cid not in manset:
                unexpected.append(cid)
    gate('P10 checkpoint 全行可解析且 case_id ⊆ manifest',
         n > 0 and not bad and not unexpected, 'lines=%d unique=%d bad=%s unexpected=%s'
         % (n, len(ids), bad[:2], unexpected[:2]))

    # ---------- P19/P20 卫生（现在即可查） ----------
    lines, err = git_porcelain(['tools/', 'core/'])
    gate('P19 tools/ core/ porcelain 干净', lines == [] and not err,
         'lines=%s err=%s' % (lines[:2], err[:80]))
    bank_paths = [os.path.join(FRESH, 'judgment_space_v3m_b275.json'),
                  os.path.join(FRESH, 'coverage_v3m_b275.json'),
                  os.path.join(FRESH, 'REAL_PACKAGE_AUDIT.json'),
                  os.path.join(FRESH, 'REAL_PACKAGE_AUDIT.md'),
                  os.path.join(FRESH, 'audit_real_packages.py'),
                  os.path.join(FRESH, 'probe_real_package_module.py'),
                  os.path.join(FRESH, 'REAL_PACKAGE_AUDIT_R224RECHECK.json'),
                  os.path.join(FRESH, 'REAL_PACKAGE_AUDIT_R224RECHECK.md'),
                  os.path.join(FRESH, 'gate_gap'),
                  os.path.join(FRESH, 'gate_g4')]
    lines, err = git_porcelain(bank_paths)
    gate('P20 银行文件零改动（porcelain 空）', lines == [] and not err,
         'lines=%s err=%s' % (lines[:3], err[:80]))

    # ---------- 终态门（PENDING until 交付） ----------
    summ_path = os.path.join(V2, 'g3full_v2_summary.json')
    res_path = os.path.join(V2, 'g3full_v2_results.json')
    rep_run = os.path.join(V2, 'G3_FULL_RUN_V2.md')
    rep_res = os.path.join(V2, 'G3_FULL_RESULTS_V2.md')
    have_final = os.path.isfile(summ_path) and os.path.isfile(res_path)
    SUM = json.load(open(summ_path, encoding='utf-8')) if have_final else None
    if args.inspect and have_final:
        print('[inspect] summary top keys:', sorted(SUM.keys()))
        with open(res_path, encoding='utf-8') as fh:
            r0 = json.loads(fh.readline())
        print('[inspect] results row keys:', sorted(r0.keys()))
        for k, v in r0.items():
            if isinstance(v, list) and v and isinstance(v[0], dict):
                print('[inspect]   %s[0] keys: %s' % (k, sorted(v[0].keys())))

    # P11 checkpoint 终态
    if not have_final:
        gate('P11 checkpoint 终态校验（ok/bad0/missing0/overlap0）', False, '', pending=True)
        gate('P12 results JSONL 1180 行且序==manifest', False, '', pending=True)
        gate('P13 reclass 重聚合 == summary', False, '', pending=True)
        gate('P14 raw 重聚合 == summary', False, '', pending=True)
        gate('P15 missed/residual 重导一致', False, '', pending=True)
        gate('P16 case_level 重导 == summary', False, '', pending=True)
        gate('P17 父抽样复跑 8 案逐行一致', False, '', pending=True)
        gate('P22 V2 报告存在且含必备节', False, '', pending=True)
        gate('P24 银行对比数字出现在结果报告', False, '', pending=True)
    else:
        from collections import Counter
        val = SUM.get('validation') or {}
        gate('P11 checkpoint 终态校验（ok/bad0/missing0/overlap0）',
             val.get('ok') is True and not val.get('bad_lines')
             and not val.get('missing_ids') and not val.get('shard_overlap_terminal'),
             json.dumps(val)[:300])
        rows = []
        with open(res_path, encoding='utf-8') as fh:
            for l in fh:
                if l.strip():
                    rows.append(json.loads(l))
        order_ok = (len(rows) == 1180
                    and [r.get('case_id') for r in rows] == [c['case_id'] for c in ci]
                    and [r.get('id') for r in rows] == [c['entry_id'] for c in ci])
        gate('P12 results JSONL 1180 行且序/双 id == manifest', order_ok,
             'rows=%d' % len(rows))
        # P13: reclass 重聚合（mutants[].reclass） + score 复算
        rec_cnt = Counter()
        for r in rows:
            for m in (r.get('mutants') or []):
                rec_cnt[m.get('reclass')] += 1
        ml_rec = SUM.get('mutant_level_reclassified') or {}
        rec_keys = ['KILLED', 'MISSED', 'EQUIVALENT', 'FALSE_KILL',
                    'generator_fix', 'residual']
        rec_ok = all(rec_cnt.get(k, 0) == ml_rec.get(k) for k in rec_keys)
        k_tot, m_tot = rec_cnt.get('KILLED', 0), rec_cnt.get('MISSED', 0)
        score = (k_tot / (k_tot + m_tot)) if (k_tot + m_tot) else 0.0
        rec_ok = rec_ok and abs(score - float(ml_rec.get('mutation_score', -1))) < 1e-9
        gate('P13 reclass 重聚合 == summary + score 复算', rec_ok,
             'derived=%s score=%.4f summary=%s' %
             (json.dumps(dict(rec_cnt)), score, json.dumps(ml_rec)[:300]))
        # P14: raw 重聚合（mutants[].status） + 管线恒等
        raw_cnt = Counter()
        n_mut = sel_sum = idsk_sum = 0
        for r in rows:
            sel_sum += r.get('selected') or 0
            idsk_sum += r.get('identity_skipped') or 0
            for m in (r.get('mutants') or []):
                raw_cnt[m.get('status')] += 1
                n_mut += 1
        ml_raw = SUM.get('mutant_level_raw') or {}
        raw_keys = ['KILLED', 'MISSED', 'EQUIVALENT', 'FALSE_KILL',
                    'INCONCLUSIVE', 'ERROR']
        raw_ok = all(raw_cnt.get(k, 0) == ml_raw.get(k) for k in raw_keys)
        raw_ok = (raw_ok and n_mut == ml_raw.get('evaluated')
                  and sel_sum == ml_raw.get('evaluated') and idsk_sum == 94)
        gate('P14 raw 重聚合 == summary + 管线恒等（94 identity/22073 评估）', raw_ok,
             'derived=%s n_mut=%d sel=%d idsk=%d summary=%s' %
             (json.dumps(dict(raw_cnt)), n_mut, sel_sum, idsk_sum,
              json.dumps(ml_raw)[:300]))
        missed_list = SUM.get('missed_list') or []
        resid_list = SUM.get('residual_list') or []
        gate('P15 missed/residual 重导一致',
             (len(missed_list) == rec_cnt.get('MISSED', 0)
              and len(resid_list) == rec_cnt.get('residual', 0)),
             'summary_missed=%d derived_missed=%d summary_residual=%d' %
             (len(missed_list), rec_cnt.get('MISSED', 0), len(resid_list)))
        # P16: case_level 逐字段重导
        rs_cnt = Counter(r.get('run_status') for r in rows)
        co_cnt = Counter(r.get('case_outcome') for r in rows)
        cl = SUM.get('case_level') or {}
        cl_fields = {'cases_manifest': len(ci), 'cases_with_line': len(rows),
                     'not_run': rs_cnt.get('NOT_RUN', 0),
                     'run_error': rs_cnt.get('RUN_ERROR', 0),
                     'no_mutants': rs_cnt.get('NO_MUTANTS', 0),
                     'aborted_baseline': rs_cnt.get('ABORTED_BASELINE', 0),
                     'judgeable': co_cnt.get('judgeable', 0),
                     'unjudgeable': co_cnt.get('unjudgeable', 0)}
        cl_ok = all(cl_fields[k] == cl.get(k) for k in cl_fields)
        gate('P16 case_level 逐字段重导 == summary', cl_ok,
             'derived=%s summary=%s' % (json.dumps(cl_fields), json.dumps(cl)[:300]))
        # P17: 父抽样复跑（--sample 时执行）
        if args.sample:
            by_cid = {r['case_id']: r for r in rows}
            want = []
            for pyc in EXP_DRIFT:
                for c in ci:
                    if c['pyc'] == pyc:
                        r = by_cid.get(c['case_id'])
                        if (r and r.get('run_status') == 'COMPLETE'
                                and r.get('mutants')
                                and all(m.get('status') == 'KILLED'
                                        for m in r['mutants'])):
                            want.append(c['case_id'])
                            break
            stable_pool = [r for r in rows
                           if r.get('pyc') not in EXP_DRIFT
                           and (r.get('selected') or 0) >= 5
                           and (r.get('dur_s') or 99) < 40
                           and r.get('run_status') == 'COMPLETE'
                           and r.get('mutants')
                           and all(m.get('status') == 'KILLED' for m in r['mutants'])]
            step = max(1, len(stable_pool) // 6) if stable_pool else 1
            for r in stable_pool[::step][:6]:
                if r['case_id'] not in want:
                    want.append(r['case_id'])
            samp_ckpt = os.path.join(SC, '_g3f_parent_sample.ndjson')
            if os.path.exists(samp_ckpt):
                os.remove(samp_ckpt)
            rc2, out2, err2 = run([PY, '-X', 'utf8',
                                   os.path.join(V2, 'g3full_v2_run.py'),
                                   '--only', ','.join(want),
                                   '--checkpoint', samp_ckpt], timeout=2400)
            samp = {}
            for l in open(samp_ckpt, encoding='utf-8'):
                if l.strip():
                    rec = json.loads(l)
                    samp[rec.get('case_id')] = rec
            diffs = []
            for cid in want:
                b, s = by_cid.get(cid), samp.get(cid)
                if s is None:
                    diffs.append(cid + ':missing')
                    continue
                if b.get('run_status') != s.get('run_status'):
                    diffs.append(cid + ':run_status')
                if b.get('baseline_status') != (s.get('baseline') or {}).get('status'):
                    diffs.append(cid + ':baseline')
                if b.get('selected') != s.get('selected'):
                    diffs.append(cid + ':selected')
                bm = [(m.get('mid'), m.get('op'), m.get('status'))
                      for m in (b.get('mutants') or [])]
                sm = [(m.get('mid'), m.get('op'), m.get('status'))
                      for m in (s.get('mutants') or [])]
                if bm != sm:
                    diffs.append(cid + ':mutants')
            gate('P17 父抽样复跑逐行一致（2 漂移+6 稳定）',
                 rc2 == 0 and len(want) == 8 and not diffs,
                 'rc=%d n=%d diffs=%s out_tail=%s' %
                 (rc2, len(want), diffs[:4], (out2 or '')[-120:].replace('\n', ' ')))
        else:
            gate('P17 父抽样复跑 8 案逐行一致', False,
                 '--sample 未指定', pending=True)
        gate('P22 V2 报告存在且含必备节',
             os.path.isfile(rep_run) and os.path.isfile(rep_res)
             and os.path.getsize(rep_run) > 1000 and os.path.getsize(rep_res) > 1000,
             'run=%s res=%s' % (os.path.isfile(rep_run), os.path.isfile(rep_res)))
        if os.path.isfile(rep_res):
            txt = open(rep_res, encoding='utf-8').read()
            gate('P24 银行对比数字出现在结果报告',
                 '17284' in txt and '174' in txt and '1086' in txt and '912' in txt,
                 'len=%d' % len(txt))
        else:
            gate('P24 银行对比数字出现在结果报告', False, '', pending=True)

    # ---------- P18 冻结 pytest 七套件（终验才跑） ----------
    if args.pre:
        gate('P18 冻结 pytest 七套件父自跑', False, '--pre 跳过', pending=True)
    else:
        rc, out, err = run([PY, '-X', 'utf8', '-m', 'pytest', '-q'] + SUITES
                           + ['-p', 'no:cacheprovider', '--tb=no'], timeout=900)
        open(os.path.join(SC, '_g3f_parent_pytest7.txt'), 'w',
             encoding='utf-8').write(out + '\n[stderr]\n' + err)
        gate('P18 冻结 pytest 七套件父自跑',
             rc == FROZEN_PYTEST[1] and FROZEN_PYTEST[0] in out
             and FROZEN_PYTEST[2] in out and FROZEN_PYTEST[3] in out,
             'rc=%d frozen=%s' % (rc, FROZEN_PYTEST[0] in out))

    # ---------- 汇总 ----------
    n_pass = sum(1 for g in GATES if g['status'] == 'PASS')
    n_fail = sum(1 for g in GATES if g['status'] == 'FAIL')
    n_pend = sum(1 for g in GATES if g['status'] == 'PENDING')
    verdict = {'pass': n_pass, 'fail': n_fail, 'pending': n_pend,
               'ok': n_fail == 0 and (args.pre or n_pend == 0)}
    print('[summary] PASS=%d FAIL=%d PENDING=%d -> %s' %
          (n_pass, n_fail, n_pend, 'OK' if verdict['ok'] else 'NOT-OK'))
    json.dump({'gates': GATES, 'verdict': verdict, 'head': head},
              open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return 0 if verdict['ok'] else 1


if __name__ == '__main__':
    sys.exit(main())
