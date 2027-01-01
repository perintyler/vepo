from shift694 import *
def params():
    p,doc=instance()
    x=p.witness(p.anchor)
    V=set(doc['coordinates'])
    S=set(doc['retained'])
    forbidden={p.chunks[j][0] for j in S}
    return p,x,V,forbidden
def initial(p,x,V,forbidden):
    incident=defaultdict(list)
    for j,q in p.obs.items():
        if p.chunks[j][0] not in forbidden and j not in p.callers:
            for i in scope(q)-V:incident[i].append(j)
    blocked=set()
    for q in p.base:
        if TRUE in q or any(-t in q for t in q):continue
        edge={abs(t) for t in q if holds(x,t)}
        if len(edge)==1:blocked.update(edge)
    change=defaultdict(set)
    for j,q in p.obs.items():
        for i in scope(q)&incident.keys()-blocked:
            if truth(x,{i},q):change[i].add(j)
    return {i:next(iter(J)) for i,J in change.items() if len(J)==1 and J<=set(incident[i])}
class Explain:
    def __init__(self,p,w):
        self.p=p
        self.w=w
        self.watch=defaultdict(list)
        self.initial=[]
        for r in sorted(p.final):
            q=tuple(sorted(set(r)-{-TRUE}))
            if TRUE in q or any(-t in q for t in q):continue
            assert q
            w.charge('index',len(q))
            if len(q)==1:self.initial.append((q[0],None,q))
            else:
                for i in q:self.watch[-i].append((None,q))
    def prove(self,j,available):
        from collections import deque
        todo=deque(self.initial)
        extra=defaultdict(list)
        p,w=self.p,self.w
        for k in [j]+sorted(available):
            for r in sorted(signed({k:p.obs[k]},p.active^{j})):
                w.charge('terms',len(r))
                if len(r)==1:todo.append((r[0],k,r))
                else:
                    for t in r:extra[-t].append((k,r))
        fixed={}
        def reason(cause,q):
            why={cause} if cause is not None else set()
            for t in q:
                w.charge('reason',len(fixed[-t]))
                why.update(fixed[-t])
            return why
        while todo:
            i,k,q=todo.popleft()
            if i in fixed:continue
            if -i in fixed:return reason(k,q)
            fixed[i]=reason(k,(t for t in q if i!=t))
            for tag,r in self.watch[i]+extra[i]:
                w.charge('scan',len(r))
                if not fixed.keys().isdisjoint(r):continue
                free=[t for t in r if -t not in fixed]
                if not free:return reason(tag,r)
                if len(free)==1:todo.append((free[0],tag,r))
def costs(p,x,V,forbidden):
    w=Work()
    e=Explain(p,w)
    data=initial(p,x,V,forbidden)
    print('initial',len(data),len(set(data.values())))
    options={}
    for i,j in sorted(data.items()):
        path,q,n=p.chunks[j]
        heavy={k for k,(z,r,b) in enumerate(p.chunks) if b>n and z not in forbidden and k not in p.callers}
        w.charge("filter",len(p.chunks))
        why=e.prove(j,heavy|p.callers.keys())
        if not why:continue
        assert j in why
        options[i]=(j,why&heavy,why&p.callers.keys())
    print('success',len(options),Counter(len(h) for j,h,c in options.values()),dict(w))
    for i,(j,h,c) in sorted(options.items()):
        print('hint',i,j,p.obs[j],sorted(h),[p.obs[t] for t in sorted(h)],len(c))
    return options
if __name__=='__main__':costs(*params())
