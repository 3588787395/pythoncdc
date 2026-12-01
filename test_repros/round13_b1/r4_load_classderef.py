# Round13 stage3 R4a: LOAD_CLASSDEREF class-body-root corpus
# (root-promotion entry, new form).  New source for this batch.
#
# This module file is the corpus source; the build script
# (test_repros/stage3_scratch/_r4a_build_v7.py) compiles it with
# CPython 3.11 (compile mode 'exec') and deterministically selects the
# nested class-body code object named 'C' (inside f) as the promoted
# root of test_repros/round13_b1/r4_load_classderef__C.pyc (16-byte pyc
# header + marshal.dumps of the compile product; no hand-crafted
# instruction stream).  The judge's co_name branch then runs the
# pipeline with top_level_code=None and legacy_v2 processes the class
# body itself.
#
# Why root promotion: the class body references the enclosing function's
# parameter x, so C's code object carries ('x',) in co_freevars and
# accesses it via LOAD_CLASSDEREF (twice: y and m).  LOAD_CLASSDEREF is
# emitted only into class-body code objects, so no module-root entry can
# expose it to the LOAD-family guard at
# core/cfg/ast_generator_v2.py:1121 (v6 measured module-root
# t=198 f=407 so=N for RULE-b620fe7fb512); the class-body code object is
# promoted to the pyc root to expose the member.


def f(x):
    class C:
        y = x
        m = x + 1

    return C
