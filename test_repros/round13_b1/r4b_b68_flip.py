def b18(ctx, rows):
    out = []
    for r in rows:
        try:
            if r < 0:
                raise ValueError(r)
        finally:
            if r < 0:
                with ctx:
                    out.append(r)
                continue
        out.append(r)
    return out
