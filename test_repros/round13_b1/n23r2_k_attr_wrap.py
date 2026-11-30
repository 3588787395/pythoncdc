# N23-R2 probe K': function-wrapped attribute store. K's module-level
# `n23_target.attr = 1` crashes legacy_v2 (AttributeError: 'ASTGeneratorV2'
# object has no attribute 'stack'); the wrapped form keeps the STORE_ATTR
# flow without the v2 dispatch crash.
# Target: flip STORE_ATTR (RULE-db3c378f2dad) symbol_observed; verify no v2
# crash and canary cleanliness.

n23_target = type("N23T", (), {})()


def _f():
    n23_target.attr = 1
