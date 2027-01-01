from compiler import compile_graph
scope = tuple(range(12))
rule = compile_graph(12, [], [(scope, "F"+"P"*4095)])
signal = compile_graph(12, [(scope, 0, 1)], [])
single = compile_graph(12, [((i,), 0, 1) for i in scope], [])
for kind, (_, layers) in enumerate((rule, signal, single)):
    widths = []
    for i, edges in enumerate(layers):
        records = {x if kind == 0 else int(bool(x)) if kind == 1 else 0
                   for x in range(2**i)}
        widths.append(len(records))
        assert len(edges) == 2*widths[-1]
    edges = [{(a,c):(b,v,g) for a,b,c,v,_,g in layer} for layer in layers]
    for x in range(4096):
        state = total = 0
        ok = True
        for i, layer in enumerate(edges):
            state,v,g = layer[state, x>>i & 1]
            total += g
            ok &= v == "P"
        assert ok == (kind != 0 or x != 0)
        assert total == (0, int(bool(x)), x.bit_count())[kind]
    print(kind, widths, 2*sum(widths), "4096 masks verified")
