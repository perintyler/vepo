from scope719 import *
from preference_cores import simplify_units
from collections import defaultdict
from heapq import heappop,heappush

def scc(V,rows,w):
    graph=defaultdict(list)
    for c in rows:
        if len(c)==2:
            a,b=c
            graph[-a].append(b)
            graph[-b].append(a)
    seen=set()
    order=[]
    for v in sorted(V):
        for seed in (v,-v):
            if seed in seen:continue
            todo=[(seed,False)]
            while todo:
                i,end=todo.pop()
                if end:order.append(i)
                elif i not in seen:
                    seen.add(i)
                    todo.append((i,True))
                    todo.extend((j,False) for j in graph[i])
                    w.charge("scc",1+len(graph[i]))
    groups={}
    for seed in reversed(order):
        if seed in groups:continue
        block={seed}
        todo=[seed]
        while todo:
            i=todo.pop()
            for t in graph[-i]:
                if -t not in groups and -t not in block:
                    block.add(-t)
                    todo.append(-t)
        j=min(block,key=abs)
        if -j in block:return None
        groups.update(dict.fromkeys(block,abs(j) if j>0 else -abs(j)))
    assert all(groups[i]==-groups[-i] for i in V)
    return groups

class Form:
    def __init__(self,args,merge=True):
        w=self.w=Work()
        rows,cost,flags=exact(args,w)
        self.bad=True
        s=simplify_units(rows,w)
        if not s:return
        fixed,tail=s
        self.fixed=fixed
        V={abs(t) for c in tail for t in c}
        # Free, unprojected variables have zero minimum extra fee.
        assert all(i in V or i in fixed or -i in fixed for i in flags)
        rep=scc(V,tail,w) if merge else {t:t for i in V for t in (i,-i)}
        if rep is None:return
        self.bad=False
        self.rep=rep
        self.V={abs(rep[i]) for i in V}
        self.base=len(cost & fixed)
        self.cost=Counter(rep[i] for i in cost&V)
        self.channels={j:rep[i] for i,j in flags.items() if i in V}
        self.on={flags[i] for i in flags.keys()&fixed}
        self.visible=set(map(abs,self.channels.values()))
        self.rows=set()
        for c in tail:
            row=frozenset(rep[i] for i in c)
            if not any(-i in row for i in row):self.rows.add(row)

def ids(bits):
    while bits:
        v=bits&-bits
        yield v.bit_length()-1
        bits-=v

def order(a,graded=True):
    w=Work()
    adj=dict.fromkeys(a.V,0)
    for c in a.rows:
        bits=sum(1<<abs(i) for i in c)
        for i in map(abs,c):adj[i]|=bits^(1<<i)
    painted=sum(1<<i for i in a.visible)
    unseen=sum(1<<i for i in a.V)^painted
    boundary=0
    while unseen:
        reach=todo=unseen&-unseen
        while todo:
            i=(todo&-todo).bit_length()-1
            todo^=1<<i
            todo|=adj[i]&unseen&~reach
            reach|=adj[i]
        boundary=max(boundary,(reach&painted).bit_count())
        unseen&=~reach
    edges=sum(x.bit_count() for x in adj.values())//2
    w.charge('edges',edges,2000000)
    heap=[]
    def push(i):
        w.charge("heap",1,2000000)
        heappush(heap,(int(graded and i in a.visible),adj[i].bit_count(),i))
    for i in adj:push(i)
    seq=[]
    width=[0,0]
    cells=0
    while heap:
        phase,d,i=heappop(heap)
        if i not in adj or d!=adj[i].bit_count():continue
        b=adj.pop(i)
        width[int(i in a.visible)]=max(width[int(i in a.visible)],d)
        cells+=1<<(1+d)
        seq.append(i)
        w.charge("fill",d)
        for j in ids(b):
            old=adj[j]
            new=(old|b) & ~(1<<i|1<<j)
            w.charge("edges",(new&~old&((1<<j)-1)).bit_count(),2000000)
            adj[j]=new
            if new.bit_count()!=old.bit_count():push(j)
    assert len(seq)==len(a.V) and (not graded or width[0]>=boundary)
    return seq,tuple(width),cells,boundary,w

def report(key,args):
    out=[]
    for merged in [False,True]:
        a=Form(args,merged)
        assert not a.bad
        desc=[len(a.V),len(a.visible),max(map(len,a.rows),default=0)]
        for g in [True,False]:
            try:
                seq,width,cells,boundary,w=order(a,g)
                desc.append([boundary,*width,cells if cells<2000000 else -cells.bit_length(),w["edges"]])
            except OverflowError as e:desc.append(str(e))
        out.append(desc)
    print(key,*out)

if __name__=='__main__':
    for key,args in cases():report(key,args)
