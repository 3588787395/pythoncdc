# Round13 stage3 R4a: _STORE_CHK_P21 corpus (half-flip-5 landing).
# Adapted verbatim from the stage-3 probe source p14_store_chk_p21.py
# (test_repros/stage3_scratch/_r4_probe_src/), probe-validated in the
# probe23 chain: the t=1-then-boolop shapes flip symbol_observed for
# RULE-4982a763071c.


def f(a, e, sink):
    t = 1
    sink(a or e)
    return t


def h(o, a, e):
    u = 2
    o.x = a or e.x
    return o.x


def k(a, b, c, sink):
    v = 3
    sink(a or b or c)
    return v


def w(a, e, sink):
    t2 = 4
    sink(a and e)
    return t2
