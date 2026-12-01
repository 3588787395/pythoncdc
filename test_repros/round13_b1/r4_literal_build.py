# Round13 stage3 R4a: _LITERAL_BUILD_OPS corpus (proved-4 landing).
# Adapted verbatim from the stage-3 probe source p13_literal_build.py
# (test_repros/stage3_scratch/_r4_probe_src/), probe-validated in the
# probe23 chain: walrus inside list/dict/set/tuple literals puts the
# literal-build members under the guard, flipping symbol_observed for
# RULE-b6cb0f6833d9.


def f(m, xs):
    r = [(n := 1), m]
    r2 = [m, (n2 := 2)]
    s = {(n3 := 3): m}
    t = ((n4 := 4), m)
    u = {m, (n5 := 5)}
    return r, r2, s, t, u


def g(a, b):
    v = [a, (n6 := b)]
    w = {(n7 := b): a}
    z = [a, (n8 := (n9 := b))]
    return v, w, z
