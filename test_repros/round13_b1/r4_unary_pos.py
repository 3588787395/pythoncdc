# Round13 stage3 R4a: UNARY_POSITIVE companion corpus (half-flip-5 landing).
# Adapted from the stage-3 probe source p11_unary.py, function k only.
# The probe23 chain measured UNARY_POSITIVE (RULE-b85ddfe6b1a8)
# so=N: inside p11 the rule resolved within the run after the
# UNARY_NEGATIVE/UNARY_INVERT evaluations at agv2:6589, so the `+x`
# projection was skipped (run_resolved).  Giving `+x` its own module file
# makes the first agv2:6589 evaluation for this pyc opname='UNARY_POSITIVE'
# and measures the projection true, flipping symbol_observed.


def k(x):
    if +x:
        return 4
    return 5
