from cuts import check,single,stream
def layer(v,todo,parents):
    if single(v,todo,parents): return True
    if not parents or not all(parents.values()): return False
    pending=set(todo[len(parents):])
    # Rebuild discovery levels for this model; production keeps layer indices.
    if not all(any(x in ps for ps in parents.values()) for x in pending): return False
    # Need to distinguish not-yet-expanded sources from discovered parents.
    if sources & pending: return False
    level={s:0 for s in sources}
    for x,ps in parents.items():
        for p in ps: level.setdefault(p,level[x]+1)
    return min(level[p] for p in pending)>max(level[x] for x in parents) and all(
        not (pending & set(ps)) or pending <= set(ps) for ps in parents.values())

import oracle
def test(g,ids,rank,cut):
    global sources
    sources=set(ids)
    return stream(g,ids,rank,cut)
oracle.stream=test
if __name__=='__main__':
    check(layer)
    g=((),)+tuple((x-1,) for x in range(1,64))+((63,),(63,))+((64,65),)*8
    for f in [None,single,layer]:
        print(test(g,tuple(range(66,74)),list(range(74)),f))
