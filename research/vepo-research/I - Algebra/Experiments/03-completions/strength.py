from certain import challenge,distances
# Vary one early route's weight by exact repetition, minimizing vertex count.
def chain(g,start,end,length):
    for _ in range(length-1):
        g[start].append(len(g))
        start=len(g)
        g.append([])
    g[start].append(end)

def example(a,b,x,y,copies):
    # w=0, v=1, A=2, B=3, P=4
    g=[[],[0],[0],[],[]]
    chain(g,2,1,a)
    chain(g,3,0,b)
    chain(g,2,4,x)
    chain(g,3,4,y)
    xs=[2]*copies+[3]
    if challenge(g,[4],xs) is not None: return
    stale=challenge(g,[4],xs,True)
    if not stale or stale[0]!=1: return
    def scores():
        d=distances(g)
        return [sum(d[s][i] for s in xs) for i in (0,1,4)]
    before=scores()
    g[4].append(1)
    after=scores()
    g[4].clear()
    if after[0]<after[1]<before[0]: return len(g),len(xs),g,xs,before,after
from itertools import product
found=[e for params in product(range(1,7),repeat=5) if (e:=example(*params))]
print(min(found) if found else 'none')
def two(a,b,x,y):
    g=[[],[0],[0],[0],[],[]]
    for head in [2,3]:
        chain(g,head,1,a)
        chain(g,head,5,x)
    chain(g,4,0,b)
    chain(g,4,5,y)
    xs=[2,3,4]
    if challenge(g,[5],xs) is not None: return
    stale=challenge(g,[5],xs,True)
    if not stale or stale[0]!=1: return
    def scores():
        d=distances(g)
        return [sum(d[s][i] for s in xs) for i in (0,1,5)]
    before=scores()
    g[5].append(1)
    after=scores()
    g[5].clear()
    if after[0]<after[1]<before[0]: return len(g),g,xs,before,after
found=[e for params in product(range(1,7),repeat=4) if (e:=two(*params))]
print(min(found) if found else 'none')
