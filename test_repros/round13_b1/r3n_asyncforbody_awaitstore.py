async def r3n_asyncforbody_awaitstore(ait, xs):
    ys = None
    async for i in ait():
        ys = [await r3n_g(x) for x in xs]
    return ys


async def r3n_g(x):
    return x
