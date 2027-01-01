def search(oracle,chains,maximum,w):
    # Each chain runs from most useful to least. Worst-case deletions can be prefixes.
    which={x:i for i,row in enumerate(chains) for x in row}
    assert len(which)==sum(map(len,chains))
    cache={}
    def visit(dead,depth):
        if dead not in cache:
            w['nodes']+=1
            cache[dead]=oracle(dead)
        W=cache[dead]
        if W is None: return dead
        if len(dead)==depth: return
        children=set()
        for key in W:
            row=chains[which[key]]
            nex=next(x for x in row if x not in dead)
            children.add(nex)
        w['edges']+=len(children)
        for key in sorted(children):
            hit=visit(dead|{key},depth)
            if hit is not None: return hit
    for d in range(maximum+1):
        hit=visit(frozenset(),d)
        if hit is not None: return hit
