"""Minimum repetitions by independent direct evaluation and graph distances."""
from itertools import product
from bank_control import rows,winner

def check(g,w,limit):
    score,b=winner(g,w)
    common=set.intersection(*(set(g[x]) for x in w))
    def margins():
        for c in common:
            need=sum(g[x][c] for x in w)-score+int(b<=c)
            assert need>=1
            for x in set(w):
                gain=g[x][b]-g[x][c]
                if gain>0:
                    yield 1+(need-1)//gain
    first=min(margins(),default=None)
    values=[g[x][c] for x in set(w) for c in common]
    if first is not None:
        assert first<=(len(w)-1)*(max(values)-min(values))
    count=0
    for k in range(limit+1):
        trials=[winner(g,w+[0]*u+[1]*(k-u))[1]!=b for u in range(k+1)]
        assert any(trials)==(trials[0] or trials[-1])==(first is not None and first<=k)
        count+=len(trials)
    return count

def dual(u,v):
    return {0:dict(enumerate(u)),1:dict(enumerate(v))}

def main():
    n=sum(check(dual(p[:3],p[3:]),w,4) for p in product(range(3),repeat=6)
          for w in ([0,1],[0,1,1]))
    print(n,"appends across all 729 three-candidate tables on two baselines")
    g=dual([1,3,6],[5,3,1])
    assert [winner(g,[0,1,1]+v)[1] for v in ([],[0],[1],[0,0],[1,1],[0,1])]==[2,0,2,0,2,1]
    assert winner(g,[0,1,1]+[0,1])==(15,1)
    v={0:{2:1,3:2},1:{2:1,3:2},4:{3:1}}
    assert winner(v,[0,1])[1]==2 and winner(v,[0,1,4])[1]==3
    def pick(w):
        return winner(v,w) if len(w)>=2 else None
    assert pick([0]) is None and pick([0,0])==(2,2)
    count=0
    for m in range(1,13):
        for D in range(2,14):
            graph={0:[],1:[]}
            w=list(range(2,m+3))
            for x in w:
                end=[]
                for c,d in enumerate((2,1) if x==2 else (1,D)):
                    point=c
                    for _ in range(1,d):
                        fresh=100+len(graph)
                        graph[fresh]=[point]
                        point=fresh
                    end.append(point)
                graph[x]=end
            g=rows(graph)
            k=m*(D-1)
            assert all(x==y or y not in g[x] for x in w for y in w)
            assert winner(g,w+[2]*(k-1))[1]==0
            assert winner(g,w+[2]*k)[1]==1
            count+=1
    print(count,"unit DAGs at cutoff and one below, support and arity controls passed")

if __name__=="__main__":
    main()
