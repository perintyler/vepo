from last import *
from collections import deque,defaultdict

def cut(f,x,y,w):
    # source side selected, sink side excluded
    assert x and y and not x&y
    arcs=defaultdict(Counter)
    top=f.total+1
    def edge(a,b,c):
        arcs[a][b]+=c
        arcs[b][a]+=0
    s,t=-1,-2
    free=f.U&~(x|y)
    f.charge(len(f.a))
    fixed=0
    for i,((a,n),count) in enumerate(Counter(zip(f.a,f.b)).items()):
        if not a&~y or not n&~x:continue
        if a&x and n&y:
            fixed+=count
            continue
        u=s if a&x else ('in',i)
        v=t if n&y else ('out',i)
        edge(u,v,count)
        if u!=s:
            for b in bits(a&free):edge(b,u,top)
        if v!=t:
            for b in bits(n&free):edge(v,b,top)
    val=fixed
    while True:
        parent={s:None}
        q=deque([s])
        while q and t not in parent:
            u=q.popleft()
            for v,c in arcs[u].items():
                w['edges']+=1
                assert w['edges']<=8000000
                if c and v not in parent:
                    parent[v]=u
                    q.append(v)
        if t not in parent:
            z=x|union(b for b in bits(free) if b in parent)
            assert f.cost(z)==val
            return val,z
        delta=top
        v=t
        while v!=s:
            u=parent[v]
            delta=min(delta,arcs[u][v])
            v=u
        val+=delta
        w['augment']+=1
        v=t
        while v!=s:
            u=parent[v]
            arcs[u][v]-=delta
            arcs[v][u]+=delta
            v=u

def tiny():
    rng=Random(11501)
    w=Counter()
    for n in range(2,9):
        for _ in range(20):
            m=[rng.randrange(1<<n) for _ in range(10)]
            g=[]
            for v in m:
                guards=[0]+[j*s for j in labels(v) for s in [-1,1]]
                g.append([(rng.randrange(10),rng.choice(guards)) for _ in range(2)])
            f=Family(fixture=(g,m,n))
            f.charge=lambda n:None
            low,z=cut(f,1,2,w)
            assert low==min(f.cost(x) for x in range(1<<n) if x&3==1)
    print('tiny',w)
if __name__=='__main__':
    tiny()
    for tag in tags:
        f=Chain(tag)
        B=reduce(and_,[b for b in f.new if b.bit_count()>=10])
        rows=stats(f,B)
        path,scores=json.loads(Path(__file__).with_name(tag+'.json').read_bytes())
        assert scores==f.costs(path)
        high=max(scores)
        low=high
        w=Counter()
        for v,u,i in rows:
            if v<high:
                b=digit(i)
                ans,z=cut(f,B^b,b,w)
                low=min(low,ans)
                route=f.span(z)
                print('cut',tag,v,u,i,ans,labels(z&~B),max(f.costs(route)))
        print(tag,low,high,w,f.w)
