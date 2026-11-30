def n23r2_c_chain(a, b, c):
    return (1 if (a and b) else 2) + (a if (b or c) else 3) + ((a or b) if (a and c) else 4)


def n23r2_c_call(a, b, c, f):
    f(1 if (a and b) else 2, a if (b or c) else 3)
