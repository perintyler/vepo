def sites(z):
    touched=[set() for _ in range(z.slots)]
    groups=[None]*z.slots
    for j,(a,b,r) in enumerate(z.edges):
        touched[a].add(j)
        touched[b].add(j)
    for i in range(z.slots):
        todo=[i]
        while todo:
            v=todo.pop()
            if groups[v]!=None:continue
            groups[v]=i
            for j in touched[v]:todo.extend(z.edges[j][:2])
    return touched,groups
