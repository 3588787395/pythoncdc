# Round13 stage3 R4a: UNARY_NEGATIVE corpus (proved-4 landing).
# Adapted from the stage-3 probe source p11_unary.py, function i only.
# The `if -x:` shape is the IfStructure-entry form whose backward scan
# reaches the UNARY_* guard at core/cfg/ast_generator_v2.py:6589 with
# opname='UNARY_NEGATIVE' (probe-validated in the probe23 chain).  The
# companion +x form lives in r4_unary_pos.py: the judge tracer's
# run_resolved skip resolves the rule within one pyc run after the first
# true+false pair, so -x and +x cannot share one module file.


def i(x):
    if -x:
        return 1
    return 0
