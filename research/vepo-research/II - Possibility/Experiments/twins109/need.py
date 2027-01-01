from normalize import *
def calculate(t,M):
    d=t.d
    C,D,P,edges,pairs=analyze(t)
    assert not M&~D
    fixed=[forced(d,v,M,M) for v in t.primary_reads]
    assert all(d.apply(u,v)==u for u,v in zip(t.primary_reads,fixed))
    free=D&~union(d.supports[v] for v in fixed)&~M
    need=defaultdict(int)
    paired=defaultdict(int)
    for p in t.exceptions:
        for b,v in p.items():
            a=forced(d,v,M,M)
            assert d.apply(v,a)==a
            need[b]=d.apply(need[b],a,True)
            for j,w in p.items():
                if j!=b:paired[b]=d.apply(paired[b],d.apply(a,w),True)
    return free,{b:v for b,v in need.items() if v},{b:v for b,v in paired.items() if v}
if __name__=="__main__":
    for tag,i in zip(tags,[0,4,57,55]):
        t=Groups(tag)
        free,need,pair=calculate(t,digit(i) if i else 0)
        print(tag,labels(free),'all',labels(sum(need)),'pair',labels(sum(pair)))
        for b,v in pair.items():
            print(b.bit_length(),labels(sum(j for j,u in need.items() if j!=b and not t.d.apply(u,v))))
        print(t.d.visits,len(t.d.nodes),len(t.d.ops))
