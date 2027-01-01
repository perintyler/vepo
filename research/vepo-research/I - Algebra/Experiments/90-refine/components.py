from refine import meet
def components(a,b):
    graph={}
    for row in a:
        for i,j in zip(a[row],b[row]):
            graph.setdefault((0,i),set()).add((1,j))
            graph.setdefault((1,j),set()).add((0,i))
    colors={}
    for node in graph:
        if node in colors:continue
        todo=[node]
        while todo:
            v=todo.pop()
            if v in colors:continue
            colors[v]=node
            todo.extend(graph[v])
    out={s:tuple(colors[0,i] for i in row) for s,row in a.items()}
    deps={v:set() for v in colors.values()}
    for row in out.values():
        for i,j in zip(row,row[1:]):
            deps[i].add(j)
    while deps:
        old=len(deps)
        deps={i:v&deps.keys() for i,v in deps.items() if v&deps.keys()}
        if len(deps)==old:return None
    return out
