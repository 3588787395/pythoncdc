def n23r2_d_ret(a, b, c):
    return (a or b) + c


def n23r2_d_expr(a, b):
    (a or b)


def n23r2_d_call(a, b, f):
    f((a or b) + 1)
