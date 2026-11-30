# N23-R2 probe B: B56 merge-value-continuation + RETURN whose first chain
# block prefix is store-free (no enclosing def store before the boolop).
# Target: RULE-1dd012303932 (_STORE_CHK_B56 @ region_ast_generator.py:55976)
# false-only negative evidence.


def n23r2_b56_right(x, y):
    return x + (y or 0)


def n23r2_b56_left(x, y):
    return (x or 0) + y
