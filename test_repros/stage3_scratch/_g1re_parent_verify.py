# _g1re_parent_verify.py — r225 父代理独立复验（lead，G1 376 重审轮）
# 全部读数父自测；不信任 builder 报告数字，只把 builder 报告当作待验声明。
import json, hashlib, os, subprocess, sys

R = r'F:\Downloads\pythoncdc-main'
FR = os.path.join(R, r'.trae\specs\achieve-any-syntax-completeness\rounds\round13\jspace_v3\fresh')
SC = os.path.join(R, r'test_repros\stage3_scratch')
TL = os.path.join(R, r'.trae\specs\attack-completeness-claims\rounds\round9\TASK5_THREE_LISTS.md')
PY = r'D:\Python\python.exe'
AUDIT = os.path.join(FR, 'audit_real_packages.py')

gates = []
def gate(name, ok, detail=''):
    gates.append({'gate': name, 'pass': bool(ok), 'detail': str(detail)[:300]})
    print(('PASS ' if ok else 'FAIL ') + name + ((' :: ' + str(detail)[:200]) if detail else ''))

def sha16(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]
def sha_full(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()

def run(args, cwd=R, timeout=900, env=None):
    e = subprocess.run(args, cwd=cwd, capture_output=True, timeout=timeout, env=env)
    return e.returncode, e.stdout.decode('utf-8', 'replace'), e.stderr.decode('utf-8', 'replace')

ENV = dict(os.environ)
ENV.pop('J3_DEPS', None)

# ---------- P01-P03 builder 交付文件 sha16/size ----------
gate('P01 RECHECK.json sha16+size',
     os.path.exists(os.path.join(FR, 'REAL_PACKAGE_AUDIT_R224RECHECK.json'))
     and sha16(os.path.join(FR, 'REAL_PACKAGE_AUDIT_R224RECHECK.json')) == 'ba856396b825d59b'
     and os.path.getsize(os.path.join(FR, 'REAL_PACKAGE_AUDIT_R224RECHECK.json')) == 256959,
     sha16(os.path.join(FR, 'REAL_PACKAGE_AUDIT_R224RECHECK.json')) if os.path.exists(os.path.join(FR, 'REAL_PACKAGE_AUDIT_R224RECHECK.json')) else 'MISSING')
gate('P02 RECHECK.md sha16+size',
     sha16(os.path.join(FR, 'REAL_PACKAGE_AUDIT_R224RECHECK.md')) == '0e1aa8d67b7aa7ee'
     and os.path.getsize(os.path.join(FR, 'REAL_PACKAGE_AUDIT_R224RECHECK.md')) == 19363,
     sha16(os.path.join(FR, 'REAL_PACKAGE_AUDIT_R224RECHECK.md')))
SCRATCH = {
 '_g1re_compare.py':'11ebd904fdd91733', '_g1re_compare_out.json':'609bb880b1f25b14',
 '_g1re_seeded_bankcopy.json':'37837f1dd6ef59ae', '_g1re_audit_rerun_probes.json':'b23d90171c726105',
 '_g1re_probe_report.py':'7c33fcd2abf60add', '_g1re_probe_report_out.json':'b4f4d4fc79222bba',
 '_g1re_env_matrix.py':'bcb8e56393ac7abf', '_g1re_env_matrix_out.json':'2f410abe0cfc371f',
 '_g1re_three_lists_check.py':'2d69d261c397dc56', '_g1re_three_lists_out.json':'360f8a4cb8dd87cd',
 '_g1re_proberun_payload_check.json':'ce601466975df4d6', '_g1re_pytest_out.txt':'fd023c5a8a948164',
 '_g1re_pytest7_out.txt':'ae86f6b547ed319d'}
bad = [n for n, h in SCRATCH.items()
       if not os.path.exists(os.path.join(SC, n)) or sha16(os.path.join(SC, n)) != h]
gate('P03 13 scratch sha16', not bad, bad)

# ---------- P04-P06 git 卫生 ----------
def gitpo(paths):
    rc, out, err = run(['git', 'status', '--porcelain', '--'] + paths)
    return rc == 0 and out.strip() == '', out.strip()[:200]
ok, d = gitpo([os.path.join(r'.trae/specs/achieve-any-syntax-completeness/rounds/round13/jspace_v3/fresh', b) for b in
               ['REAL_PACKAGE_AUDIT.json', 'REAL_PACKAGE_AUDIT.md', 'judgment_space_v3m_b275.json',
                'coverage_v3m_b275.json', 'COVERAGE_V3M_B275.md', 'audit_real_packages.py',
                'probe_real_package_module.py']])
gate('P04 banked 7 files porcelain empty', ok, d)
ok, d = gitpo(['tools/', 'core/'])
gate('P05 tools/core porcelain empty', ok, d)
ok, d = gitpo(['tests/'])
gate('P06 tests porcelain empty', ok, d)

# ---------- P07-P12 银行文件与读数 ----------
B = json.load(open(os.path.join(FR, 'REAL_PACKAGE_AUDIT.json'), encoding='utf-8'))
S = json.load(open(os.path.join(FR, 'judgment_space_v3m_b275.json'), encoding='utf-8'))
C = json.load(open(os.path.join(FR, 'coverage_v3m_b275.json'), encoding='utf-8'))
gate('P07 probe script sha == banked; audit script sha16 == 7c8215bef51ce5e2',
     sha_full(os.path.join(FR, 'probe_real_package_module.py')) == B.get('probe_script_sha256')
     and sha16(AUDIT) == '7c8215bef51ce5e2', sha16(AUDIT))
gate('P08 space sha16', sha16(os.path.join(FR, 'judgment_space_v3m_b275.json')) == '1e5b789949c67912', '')
gate('P09 coverage sha16', sha16(os.path.join(FR, 'coverage_v3m_b275.json')) == 'e8f553f57c76a5f1', '')
gate('P10 space 1556/excluded 376',
     len(S['entries']) == 1556 and sum(1 for e in S['entries'] if e.get('excluded')) == 376, '')
EXP_TOT = {"J_total": 1556, "covered_5tuple": 1180, "probe_only": 0, "unexecuted": 0, "n/a": 0,
           "inconclusive": 0, "excluded": 376, "uncovered": 376, "semantic_failures": 0,
           "green": 1180, "coverage_pct": 75.83547557840618}
gate('P11 coverage totals exact', C.get('totals') == EXP_TOT, json.dumps(C.get('totals'))[:200])
ok = all(B['readings'].get(k) == v for k, v in
         [('J_total', 1556), ('covered_5tuple', 1180), ('excluded', 376), ('uncovered', 376),
          ('semantic_failures', 0), ('green', 1180)])
gate('P12 banked readings == coverage totals', ok and B['readings']['coverage_pct'] == 75.83547557840618, '')

# ---------- P13-P14 7 pyc + 7 p_j 磁盘重算 ----------
sizes = {'trade_info_utils.pyc': 83014, 'trade_live_broker.pyc': 212327, 'scheduler.pyc': 41237,
         'quote_handler.pyc': 73417, 'function.pyc': 92306, 'live.pyc': 21828, 'aes_encrypt.pyc': 6883}
pyc_ok, pyc_detail = True, []
for p in B['pycs']:
    full = os.path.join(R, p['pyc'].replace('/', os.sep))
    h = sha_full(full)
    base = os.path.basename(p['pyc'])
    if not (h == p['sha256'] and os.path.getsize(full) == p['size'] == sizes[base]):
        pyc_ok = False; pyc_detail.append(base)
gate('P13 7 pyc sha256+size disk recompute', pyc_ok, pyc_detail)
gate('P13b pyc entries sum 376', sum(p['entries'] for p in B['pycs']) == 376, '')
pj_ok, pj_detail = True, []
for p in B['pycs']:
    for rel, want in zip(p['p_j'], p['p_j_sha256']):
        full = os.path.join(R, rel.replace('/', os.sep))
        if sha_full(full) != want:
            pj_ok = False; pj_detail.append(rel)
gate('P14 7 p_j sha256 disk recompute', pj_ok, pj_detail)

# ---------- P15-P18 1:1 审计⟷空间 ----------
bank_ids = [e['id'] for e in B['entries']]
exc = [e for e in S['entries'] if e.get('excluded')]
exc_ids = [e['id'] for e in exc]
gate('P15 376 ID set equality (audit⟷space)',
     len(bank_ids) == 376 == len(exc_ids) and set(bank_ids) == set(exc_ids) and len(set(bank_ids)) == 376, '')
byid = {e['id']: e for e in exc}
mis = []
for a in B['entries']:
    s = byid[a['id']]
    if a['pyc'] != s['pyc'] or a['p_j'] != s['p_j']: mis.append(a['id'] + ':paths'); continue
    if s['pyc_sha256'] != sha_full(os.path.join(R, s['pyc'].replace('/', os.sep))): mis.append(a['id'] + ':pycsha'); continue
    if s['p_j_sha256'] != sha_full(os.path.join(R, s['p_j'].replace('/', os.sep))): mis.append(a['id'] + ':pjsha')
gate('P16 1:1 376×(pyc,pyc_sha,p_j,p_j_sha) vs disk', not mis, mis[:5])
NOD = {'JS-DECORATOR-001','JS-DECORATOR-002','JS-DECORATOR-005','JS-DECORATOR-006','JS-DECORATOR-007',
       'JS-DECORATOR-008','JS-DECORATOR-009','JS-DECORATOR-010','JS-DECORATOR-011','JS-DECORATOR-012',
       'JS-DECORATOR-015','JS-DECORATOR-016'}
nd = {e['id'] for e in B['entries'] if not e['dedicated_probe']}
gate('P17 dedicated 364/12; 12 = aes JS-DECORATOR 集',
     sum(1 for e in B['entries'] if e['dedicated_probe']) == 364 and nd == NOD
     and all(byid[i]['pyc'].endswith('fly/common/aes_encrypt.pyc') for i in nd), '')
ml = B['module_level']
ml_ids = {r['id'] for r in ml}
ent_ml = {e['id'] for e in B['entries'] if e['module_level']}
gate('P18 module_level 10=9+1, JS-DECORATOR-009 唯一缺 claimed host',
     len(ml) == 10 and ml_ids == ent_ml
     and sum(1 for r in ml if r['p_j_claimed_host_present']) == 9
     and [r['id'] for r in ml if not r['p_j_claimed_host_present']] == ['JS-DECORATOR-009'], '')

# ---------- P19-P20 summary/conclusion ----------
sm = B['summary']
gate('P19 banked summary values',
     sm['excluded'] == 376 and sm['distinct_pyc'] == 7 and sm['pyc_ok'] == 1 and sm['pyc_blocked'] == 6
     and sm['module_level'] == 10 and sm['module_level_claimed_host_present'] == 9
     and sm['non_module_level'] == 366 and sm['dedicated_probe_entries'] == 364
     and sm['no_dedicated_probe_entries'] == 12 and sm['closable_now'] == 0, '')
gate('P20 banked conclusion 0 of 376', '0 of 376' in B['conclusion'], B['conclusion'][:80])

# ---------- P21 父 Run A（确定性，无 --run-probes） ----------
runA_out = os.path.join(SC, '_g1re_parent_runA.json')
rc, out, err = run([PY, '-X', 'utf8', AUDIT, '--out', runA_out], env=ENV)
gate('P21a Run A exit0 + stdout 读数',
     rc == 0 and 'excluded=376' in out and 'pyc=7' in out and 'ok=0' in out and 'blocked=7' in out
     and 'module_level=10' in out and 'claimed_host=9' in out and 'closable=0' in out,
     out.strip()[:120])
same = open(runA_out, 'rb').read() == open(os.path.join(FR, 'REAL_PACKAGE_AUDIT_R224RECHECK.json'), 'rb').read()
gate('P21b 父 Run A == builder RECHECK.json 逐字节', same, '')

# ---------- P22-P24 父 Run B（--run-probes） ----------
runB_out = os.path.join(SC, '_g1re_parent_runB.json')
rc, out, err = run([PY, '-X', 'utf8', AUDIT, '--run-probes', '--out', runB_out], env=ENV, timeout=900)
RB = json.load(open(runB_out, encoding='utf-8'))
gate('P22a Run B exit0 + 6 FAIL + 1 OK',
     rc == 0
     and sum(1 for p in RB['probes'].values() if p['status'] == 'FAIL') == 6
     and sum(1 for p in RB['probes'].values() if p['status'] == 'OK') == 1, out.strip()[:120])
prob_ok, prob_d = True, []
for k, pb in RB['probes'].items():
    b = B['probes'][k]
    for f in ('status', 'exit_code', 'first_line', 'output_tail', 'error_type'):
        if pb.get(f) != b.get(f):
            prob_ok = False; prob_d.append(k.split('/')[-1] + ':' + f)
    if '--deps' in pb.get('command', ''):
        prob_ok = False; prob_d.append(k.split('/')[-1] + ':deps-in-cmd')
gate('P22b Run B 7 探针判定字段+output_tail == 银行, 新命令无 --deps', prob_ok, prob_d[:6])
tails = [p['output_tail'] for k, p in RB['probes'].items() if p['status'] == 'FAIL']
aes = RB['probes']['site-packages/fly/common/aes_encrypt.pyc']
gate('P23 6 FAIL 全 TickDataCache + aes OK globals 22',
     all('IQCommon.data.TickDataCache' in t for t in tails)
     and aes['status'] == 'OK' and 'globals 22' in aes['first_line'], '')
sameB = open(runB_out, 'rb').read() == open(os.path.join(SC, '_g1re_audit_rerun_probes.json'), 'rb').read()
gate('P24 父 Run B == builder 探针产物逐字节', sameB, '')

# ---------- P25-P26 挂账清单 ----------
gate('P25 TASK5_THREE_LISTS sha256',
     sha_full(TL) == '44ec13a8884186a9a93a86727a94d30310fa9ea9797d5d26559013a3ca021068', sha16(TL))
tl_lines = open(TL, encoding='utf-8').read().splitlines()
seg = '\n'.join(tl_lines[1794:1801])  # rr-v5r76 段 = L1795-1801（文件恰 1801 行）
gate('P26 挂账段聚合词命中',
     all(w in seg for w in ('376', 'TickDataCache', 'JS-DECORATOR-009', '364', '可诚实闭合')),
     seg.splitlines()[0][:80] if seg else 'EMPTY')

# ---------- P27 环境矩阵 ----------
rcw, _, _ = run(['wsl.exe', '--status'], timeout=60)
rcd, _, _ = run(['where.exe', 'docker'], timeout=30)
rcp, _, _ = run(['where.exe', 'podman'], timeout=30)
gate('P27 env: wsl rc=50, docker/podman 无, j3deps 无',
     rcw == 50 and rcd != 0 and rcp != 0 and not os.path.exists(r'D:\temp\opencode\j3deps'),
     f'wsl={rcw} docker={rcd} podman={rcp}')

# ---------- P28 冻结 pytest 七套件 ----------
suites = ['tests/test_algorithm_correctness.py', 'tests/test_deep_nesting_pressure.py',
          'tests/test_control_flow_completeness_matrix.py', 'tests/test_complete_syntax_coverage.py',
          'tests/test_boundary_cases.py', 'tests/test_core_functional.py',
          'tests/test_repo_tool_hygiene.py']
rc, out, err = run([PY, '-X', 'utf8', '-m', 'pytest', '-q'] + suites + ['-p', 'no:cacheprovider', '--tb=no'], timeout=600)
open(os.path.join(SC, '_g1re_parent_pytest7.txt'), 'w', encoding='utf-8').write(out + '\n[stderr]\n' + err)
gate('P28 冻结 pytest 逐字命中',
     rc == 1 and '2 failed, 282 passed, 2 xpassed' in out
     and 'test_B01_simple_if_then_else_merge' in out and 'test_BOUNDARY_02_large_function' in out,
     out.strip().splitlines()[-1] if out.strip() else 'no output')

# ---------- P29 RECHECK.md 内容抽查 ----------
md = open(os.path.join(FR, 'REAL_PACKAGE_AUDIT_R224RECHECK.md'), encoding='utf-8').read()
gate('P29 RECHECK.md 关键读数在场',
     all(w in md for w in ('closable_now = 0/376', 'G1 维持 FAIL', 'ba856396b825d59b',
                           '1e5b789949c67912', 'e8f553f57c76a5f1', '2 failed, 282 passed, 2 xpassed',
                           'closable_now = 0/376')), '')

n_pass = sum(1 for g in gates if g['pass'])
print(f'\n===== PARENT VERIFY: {n_pass}/{len(gates)} PASS =====')
json.dump({'round': 'r225', 'n_pass': n_pass, 'n_total': len(gates), 'gates': gates},
          open(os.path.join(SC, '_g1re_parent_verify_out.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
sys.exit(0 if n_pass == len(gates) else 1)
