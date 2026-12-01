# Round13 stage3 R4a: STORE_DEREF function-root corpus (root-promotion
# entry, new form).  Adapted from the stage-3 probe source
# p06b_store_deref.py (test_repros/stage3_scratch/_r4_probe_src2/).
#
# This module file is the corpus source; the build script
# (test_repros/stage3_scratch/_r4a_build_v7.py) compiles it with
# CPython 3.11 (compile mode 'exec') and deterministically selects the
# nested code object named 'f' as the promoted root of
# test_repros/round13_b1/r4_store_deref__f.pyc (16-byte pyc header +
# marshal.dumps of the compile product; no hand-crafted instruction
# stream).  The judge's co_name branch then runs the pipeline with
# top_level_code=None and legacy_v2 processes f itself.
#
# Why root promotion: the walrus (w := 3) with the inner closure makes w
# a cellvar, so f's code object contains STORE_DEREF.  A module root can
# never observe it (CPython 3.11 module level has no cellvars and
# agv2 is a top-level-only pipeline; v6 measured module-root
# t=23 f=46 so=N for RULE-5949b5021f68), so the nested function code
# object is promoted to the pyc root to expose the STORE_DEREF member to
# the guard at core/cfg/ast_generator_v2.py:938.


def f(y):
    z = (w := 3) + y

    def inner():
        return w

    return z + inner()
