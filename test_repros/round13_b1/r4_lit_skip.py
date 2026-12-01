# Round13 stage3 R4a: _lit_skip_ops corpus (proved-4 landing).
# Adapted verbatim from the stage-3 probe source p20_lit_skip.py
# (test_repros/stage3_scratch/_r4_probe_src/), probe-validated in the
# probe23 chain: the walrus + call-chain shapes flip symbol_observed for
# RULE-8b54bff8cdbb.


def f(h, m):
    q = (n2 := 1) + h(n2)
    p = (n3 := m) + h(n3)
    return q, p


def g(h, m, k):
    r = (n4 := m) + h(n4) + k(n4)
    return r


def s(fmt, m):
    t = f"v{(n5 := m)}w{n5}"
    return t
