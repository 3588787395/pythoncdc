# Round13 stage3 R4a: _BIND_UNPACK_OPS corpus (half-flip-5 landing).
# Adapted verbatim from the stage-3 probe source p12_bind_unpack.py
# (test_repros/stage3_scratch/_r4_probe_src/), probe-validated in the
# probe23 chain: the with-as tuple/list/star unpack shapes put the
# UNPACK_SEQUENCE/STORE-family members under the bind guard at
# core/cfg/region_analyzer.py:16990, flipping symbol_observed for
# RULE-a6c5590d7e93.


def f(cm, a, b, c):
    with cm() as (a, (b, c)):
        pass
    return a, b, c


def h(cm, a, rest):
    with cm() as (a, *rest):
        pass
    return a


def k(cm, p, q, r, s):
    with cm() as [p, (q, [r, s])]:
        pass
    return p


def w(cm, d, e, gh):
    with cm() as (d, [e, (gh,)]):
        pass
    return d
