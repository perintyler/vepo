from envelope import History, supported
from itertools import product, combinations
from math import inf
from collections import Counter

def oracle(g):
    n=len(g)
    d=[[0 if i==j else 1 if j in g[i] else inf for j in range(n)] for i in range(n)]
    for k in range(n):
        for row in d:
            for j in range(n):
                row[j]=min(row[j],row[k]+d[k][j])
    def query(xs):
        heads=tuple(dict.fromkeys(x for x in xs if all(y==x or d[y][x]==inf for y in xs)))
        def choose(word):
            if len(word)<2:return None
            val,v=min((sum(d[x][j] for x in word),j) for j in range(n))
            return v if val!=inf else None
        return heads,choose(heads),choose(xs)
    return query

def exhaustive():
    stats=Counter()
    for mask in range(64):
        g={i:tuple(j for j in range(i) if mask>>(i*(i-1)//2+j)&1) for i in range(4)}
        pure=oracle(g)
        for a,b in combinations(range(4),2):
            h=History(g,a,b)
            for v,(i,j) in h.witness.items():
                assert pure((a,)*i+(b,)*j)[2]==v
            stats['columns']+=len(h.witness)
            stats['full']+=len(g)
            graph=g.copy()
            for x,ps in [(4,(a,b)),(5,(a,4)),(6,(b,5)),(7,())]:
                h.append(x,ps)
                graph[x]=ps
            query=oracle(graph)
            for n in (2,3):
                for xs in product((a,b,4,5,6,7),repeat=n):
                    assert h.observe(xs)==query(xs),(graph,xs)
                    stats['queries']+=1
    print(dict(stats))

def adversarial():
    # Three nondominated points, with and without an exact singleton weight.
    for mid in (3,4):
        pts={0:(mid,mid),1:(1,5),2:(5,1)}
        left={x:pt[0] for x,pt in pts.items()}
        right={x:pt[1] for x,pt in pts.items()}
        win=supported(left,right)
        assert (0 in win)==(mid==3)
        print(pts,win)
    # Equal slopes and a many-way tie at exactly 1/2.
    assert set(supported({0:2,1:1,2:3,3:2,4:4},{0:2,1:3,2:1,3:2,4:4}))=={0,1,2}
    for shortcut in (False,True):
        graph={0:(),1:(0,),2:(1,0) if shortcut else (1,)}
        pure=oracle(graph)
        graph[3]=(1,0)
        print('shortcut',shortcut,'new query',oracle(graph)((2,3)))
        assert oracle(graph)((2,3))[2]==(0 if shortcut else 1)
        for word in product(range(3),repeat=3):
            assert pure(word)[2]==min(word)
    long={0:(),**{i:(i-1,) for i in range(1,1024)},1024:(1023,),1025:(1023,)}
    assert len(History(long,1024,1025).witness)==3
    print('fork',len(long),'->',3)
    print('independent isolated sources',len(History({0:(),1:()},0,1).witness))
if __name__=='__main__':
    exhaustive()
    adversarial()
