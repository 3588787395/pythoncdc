# -*- coding: utf-8 -*-
"""Build the EXTENDED_ARG flip probe (v11):
walrus-if head with 300 const refs (head block never scanned by the 24 anchors),
then-block's first instruction = EXTENDED_ARG-prefixed LOAD_CONST (const idx 301 >= 256).
The then-block is the FIRST funnel-scanned block (verified via p07f) -> the run's
first guard-TRUE evaluation observes opname == 'EXTENDED_ARG' -> projection TRUE.
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # repo root via test_repros/stage3_scratch -> repo
SCRATCH = os.path.join(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(SCRATCH, '_r4_probe_src2')
os.makedirs(SRC_DIR, exist_ok=True)

consts = ', '.join(repr('s%d' % i) for i in range(300))
src = (
    "c = 1\n"
    "if (x := (c, %s)):\n"
    "    y = 'zfinal'\n"
    "z = 3\n" % consts
)
path = os.path.join(SRC_DIR, 'p07j_extarg_flip.py')
with open(path, 'w', encoding='utf-8') as fh:
    fh.write(src)
print('wrote', path, len(src), 'bytes')
