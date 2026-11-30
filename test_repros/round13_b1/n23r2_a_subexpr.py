# N23-R2 probe A: BoolOp as a sub-expression of a larger assignment rhs where
# the prefix of the first chain block carries no store-family instruction.
# Target: RULE-60c852acef19 (_STORE_CHK @ region_ast_generator.py:55355)
# false-only negative evidence.


def n23r2_a_sum(a, b, c):
    x = (a or b) + c
    return x


def n23r2_a_kline(end):
    end_time = int(end[0:8] + (end[8:12] or '1530'))
    return end_time
