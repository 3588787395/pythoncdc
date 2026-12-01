# -*- coding: utf-8 -*-
"""1) Verify 3.11 8-bit opargs: 300-param function -> EXTENDED_ARG on STORE_FAST.
2) Verify v11 structure: walrus-if head with 300 consts, then-block starts with
   EXTENDED_ARG-prefixed LOAD_CONST (const index >= 256)."""
import dis

print('=== test 1: 300 params, z local ===')
params = ', '.join('a%d' % i for i in range(300))
src1 = 'def f(%s):\n    z = 1\n' % params
code1 = compile(src1, '<t1>', 'exec')
fcode = code1.co_consts[0]
print('varnames len:', len(fcode.co_varnames), 'z index:', fcode.co_varnames.index('z'))
for ins in dis.get_instructions(fcode):
    print('%4d %-26s arg=%r%s' % (ins.offset, ins.opname, ins.arg, ' TGT' if ins.is_jump_target else ''))

print()
print('=== test 2: v11 walrus-if 300 consts ===')
consts = ', '.join(repr('s%d' % i) for i in range(300))
src2 = 'c = 1\nif (x := (c, %s)):\n    y = "zfinal"\nz = 3\n' % consts
code2 = compile(src2, '<t2>', 'exec')
print('co_consts len:', len(code2.co_consts))
for ins in dis.get_instructions(code2):
    if ins.offset > 640:
        break
for ins in dis.get_instructions(code2):
    print('%5d %-26s arg=%r%s' % (ins.offset, ins.opname, ins.arg, ' TGT' if ins.is_jump_target else ''))
