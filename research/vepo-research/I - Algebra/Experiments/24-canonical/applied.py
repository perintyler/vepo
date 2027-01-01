from itertools import combinations, combinations_with_replacement
from math import inf
from ancestor_color import Oracle,World
from canonical import compile_table,observe


def subsets(ids):
    for n in range(len(ids)+1):
        yield from combinations(ids,n)


def grow(table, name, parents, width):
    # parents are indices within the current interface, never hidden IDs
    result={}
    for v,column in table.items():
        cost=min((column[i] for i in parents),default=inf)
        result[v]=column+(cost+1,)
    result[name]=(inf,)*width+(0,)
    return result


def graph(x):
    g={v:[] for v in range(5)}
    for sink,profile in enumerate(((x,6-x),(1,5),(5,1))):
        for source,length in zip((3,4),profile):
            while length>1:
                nxt=len(g)
                g[source].append(nxt)
                g[nxt]=[]
                source=nxt
                length-=1
            g[source].append(sink)
    return g


def exact(g,inputs):
    world=World(g,dict.fromkeys(g,0))
    return dict(zip(sorted(g),zip(*(world.distances(i) for i in inputs))))


def run(oracle):
    canonical=[]
    checks=0
    for x in (2,3,4):
        g=graph(x)
        base=exact(g,[3,4])
        sig,wit=compile_table(oracle,base)
        assert sig[0]==(3,3)
        canonical.append(sig)
        for a in subsets(range(2)):
            first=grow(sig,100,a,2)
            for b in subsets(range(3)):
                # The second new ID interleaves old labels, testing rank ties.
                ids=[3,4,100,-1]
                graph2={**g,100:tuple(ids[i] for i in a),-1:tuple(ids[i] for i in b)}
                truth=exact(graph2,ids)
                result=grow(first,-1,b,3)
                for size in range(2,5):
                    for word in combinations_with_replacement(range(4),size):
                        answer=min((sum(col[i] for i in word),v) for v,col in truth.items())
                        expected=answer if answer[0]!=inf else None
                        assert observe(result,[word.count(i) for i in range(4)])==expected
                        checks+=1
    assert canonical[0]==canonical[1]==canonical[2]
    print('profiles',len(canonical),'columns',len(base),len(canonical[0]),
          'comparisons',checks,'solver calls',oracle.work['LP'])


if __name__=='__main__':
    oracle=Oracle(1277)
    try:
        run(oracle)
    finally:
        oracle.close()
