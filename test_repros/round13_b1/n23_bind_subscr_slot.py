def n23_bind(container, ctx):
    with ctx as (container[0], flag):
        pass
