# Round13 stage3 R4a: _v105_sub_attr corpus (half-flip-5 landing).
# Adapted verbatim from the stage-3 probe source p23_v105.py
# (test_repros/stage3_scratch/_r4_probe_src/), probe-validated in the
# probe23 chain: the subscript-store/attr-store then ternary shapes flip
# symbol_observed for RULE-048e69dc7408.


def f(d, a, b, c):
    d['n'] = len(d)
    x = a if (b and c) else 2
    return x


def h(o, c):
    o.x = 2
    y = 1 if c else 2
    return y


def k(d, a, b):
    d['m'] = a
    z = (a or b) if b else a
    return z


def w(o, a, b):
    o.y = a
    q = a if b else b
    return q
