def n23_outer():
    value = 1

    def n23_inner():
        nonlocal value
        value = 2

    n23_inner()
    return value
