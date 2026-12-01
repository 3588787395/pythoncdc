# -*- coding: utf-8 -*-
"""R4b: rerun the official v8 judge with readable UTF-8 log capture.

Writes proof records / manifest to RERUN scratch paths so the official v8
files (sha16 90d15e27568ff72a / c0f446bac7f6a710) stay untouched. The
rerun + compare_b1(old vs new) doubles as a determinism check: rule
verdicts must be identical (timing fields may differ).
"""
import subprocess, sys, os

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(REPO)

CMD = [
    r'D:/Python/python.exe', '-X', 'utf8', 'tools/completeness/rule_proof_check.py',
    '--universe', '.trae/specs/achieve-any-syntax-completeness/rounds/round13/rows/universe_v6_rebased.json',
    '--manifest', '.trae/specs/achieve-any-syntax-completeness/rounds/round13/jspace_v3/fresh/gate_g4/manifest_v3.json',
    '--traces', '.trae/specs/achieve-any-syntax-completeness/rounds/round13/jspace_v3/fresh/gate_g4/traces_v4.json',
    '--jspace', 'test_repros/stage3_scratch/judgment_space_stage3_b1_v8.json',
    '--out', 'test_repros/stage3_scratch/_r4b_judge_v8_rerun_records.json',
    '--manifest-out', 'test_repros/stage3_scratch/_r4b_judge_v8_rerun_manifest.json',
    '--counting', 'b1', '--also-legacy', '--structural-negative',
]

LOG = os.path.join(REPO, 'test_repros', 'stage3_scratch', '_r4b_judge_v8_log.txt')

with open(LOG, 'w', encoding='utf-8', newline='\n') as log:
    log.write(' '.join(CMD) + '\n\n')
    log.flush()
    p = subprocess.Popen(CMD, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         text=True, encoding='utf-8', errors='replace')
    for line in p.stdout:
        log.write(line)
        log.flush()
    rc = p.wait()
    log.write('\n[exit code: %d]\n' % rc)

print('judge rerun exit=%d log=%s' % (rc, LOG))
sys.exit(rc)
