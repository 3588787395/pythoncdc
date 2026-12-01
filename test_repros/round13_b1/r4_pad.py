# Round13 stage3 R4a: _pad corpus (half-flip-5 landing).
# Adapted verbatim from the stage-3 probe source p21_pad.py
# (test_repros/stage3_scratch/_r4_probe_src/), probe-validated in the
# probe23 chain: dict-comprehension conditional/or keys flip
# symbol_observed for RULE-51cc986d9724.


def f(it, c, d, h, a, b):
    r = {(a if c else d): h(a) for a in it}
    s = {(a or b): h(a) for a in it if a}
    return r, s


def g(it, c, d, h, a, b, log):
    u = {(a if c else d): (b or log(a)) for a in it}
    return u


def k(items, c, x, y):
    w = {(x if c else y): str(x) for x in items}
    return w
