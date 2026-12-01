async def w5(ctx, h, sink, b, c):
    with ctx as f:
        await h()
        return sink((f := 1), b if c else 0)
