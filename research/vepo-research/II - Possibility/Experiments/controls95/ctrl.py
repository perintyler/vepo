from switch import *
from functools import cache
def bit(i):return 1<<(i-1)
def labels(x):return tuple(v.bit_length() for v in bits(x))

def reach(d,g,rows,controls,donors,w):
    size=1<<len(controls)
    U=(1<<size)-1
    guards={t:sum(1<<k for k in range(size) if k>>i&1) for i,t in enumerate(controls)}
    guards.update({-t:U^x for t,x in guards.items()})
    parents=[[] for _ in g]
    for i,edges in enumerate(g):
        w['edges']+=len(edges)
        assert w['edges']<10000000
        for j,l in edges:parents[j].append((i,guards.get(l,U)))
    live={}
    for b in bits(donors):
        y=[U if m&b else 0 for _,m,*_ in rows]
        todo=deque(i for i,v in enumerate(y) if v)
        done=[0]*len(g)
        while todo:
            u=todo.popleft()
            v=y[u]^done[u]
            if not v:continue
            done[u]=y[u]
            w['edges']+=len(parents[u])
            assert w['edges']<10000000
            for i,gate in parents[u]:
                if v&gate&~y[i]:
                    y[i]|=v&gate
                    todo.append(i)
        live[b]=y
    @cache
    def project(v,force):
        if v<=1:return v*U
        j,l,h=d.node[v]
        if force and j==79:return project(h,force)
        return project(l,force)&guards.get(-j,U)|project(h,force)&guards.get(j,U)
    return U,live,project

def refine(cases,value,bit):
    for (e,f),mask in cases.items():
        if mask&value:yield (e|bit,f),mask&value
        if mask&~value:yield (e,f),mask&~value
def trial(controls,donors):
    d,g,r,p,H,E,F=load()
    K=sum(map(bit,controls))
    T=sum(map(bit,donors))&H&~K
    w=Counter()
    U,live,project=reach(d,g,r,controls,T,w)
    req=Counter()
    issues=Counter()
    for i,e in enumerate(E):
        if not e:continue
        cases={(0,(F[i]&~K)&~T):U}
        for b,y in live.items():
            value=U&~y[i]
            more={}
            for (a,f),z in cases.items():
                if z&value:more[a,f|b]=z&value
                if z&~value:more[a,f]=z&~value
            cases=more
        for b,v in p[i].items():
            cases=dict(refine(cases,project(v,False),b))
        problems=set()
        for (a,f),z in cases.items():
            if not a:continue
            if a.bit_count()>f.bit_count() and f&bit(79):
                a=sum(b for b,v in p[i].items() if project(v,True)&z)
                f&=~bit(79)
            req[a,f]+=1
            if a.bit_count()>f.bit_count():problems.add((a,f))
        if problems:
            w['bad']+=1
            if e.bit_count()>F[i].bit_count():w['prior']+=1
            issues.update(problems)
        assert len(req)<100000
    print('control',controls,'donors',labels(T),'work',w,'requirements',len(req))
    print('capacity',[(labels(e),labels(f),z) for (e,f),z in issues.most_common(10)])
    print('shapes',Counter((e.bit_count(),f.bit_count()) for e,f in req).most_common(14))
    return H,req

defaults=[7,10,14,21,28,62,70,71,79,84,85,86,93,100,114,115,118,123,128,129,139,144]
if __name__=='__main__':
    H,req=trial([15,23,77,95],defaults)
    Path(sys.argv[1],'req.json').write_text(json.dumps([H,sorted(req)]))
