# Round13 stage3 R4a: DELETE_GLOBAL corpus (proved-4 landing).
# Adapted from the stage-3 probe source p01_delete_global.py
# (test_repros/stage3_scratch/_r4_probe_src/), probe-validated in the
# probe23 chain: the four del-global shapes put the DELETE_GLOBAL member
# under the DELETE-family guard, flipping symbol_observed for
# RULE-8a6101820c9d.


def f():
    global G
    del G


def g(flag):
    global H
    if flag:
        del H
    return flag


def h(items):
    global K
    for it in items:
        del K
    return items


def k(flag, items):
    global M
    if flag:
        for it in items:
            del M
    else:
        del M
    return flag
