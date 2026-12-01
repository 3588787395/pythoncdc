def k3(xs, x, y, z):
    b = [(x or y) and ('p' if z else 'q') for x in xs]
    return b
