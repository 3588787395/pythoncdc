def n23r2_l_classbody():
    x = 0

    class _C:
        nonlocal x
        x = 1

    return x
