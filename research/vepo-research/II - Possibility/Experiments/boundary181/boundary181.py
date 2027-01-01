from detect180 import *
class Boundary(Graph):
    def record(self,L,e,x):
        self.w.charge('subsume',len(self.keep))
        if not L or any(k&L==k for k in self.keep):return
        self.w.charge('insert',1,100000)
        for k in list(self.keep):
            if L&k==L:del self.keep[k]
        self.keep[L]=e,x
    def build(self):
        near=[]
        may=[]
        pending=[]
        for e,seed in self.events.items():
            p,i,k=e
            x=list(self.target)
            x[p]=i
            L=self.bounds(seed,dict(enumerate(x)),True)&self.q
            self.record(L,e,tuple(x))
            if self.target[p] in (i,k):near.append(L)
            H=self.bounds(seed,{},True)&self.q
            may.append(H)
            if H:pending.append((H.bit_count(),e))
        for size,e in sorted(pending):
            allowed=[tuple(range(d)) for d in self.dims]
            allowed[e[0]]=(e[1],)
            self.search(e,allowed)
        return near,may
    def search(self,e,D):
        self.w.charge('nodes',1,100000)
        seen=todo=self.events[e]
        incoming={}
        while todo:
            j=todo&-todo
            todo^=j
            self.w.charge('force',len(self.rev[j])+1)
            for p,v,lo,hi in self.rev[j]:
                if not hi&~seen:continue
                if len(D[p])==1:
                    extra=v[D[p][0]]&~seen
                else:
                    if p not in incoming:incoming[p]=[0]*self.dims[p]
                    data=incoming[p]
                    extra=~seen
                    for i in D[p]:
                        data[i]|=v[i]
                        extra&=data[i]
                todo|=extra
                seen|=extra
        L=seen&self.q
        self.w.charge('subsume',len(self.keep))
        if L and any(k&L==k for k in self.keep):return
        choices=[]
        x=[d[0] for d in D]
        for p,data in incoming.items():
            safe=tuple(i for i in D[p] if not data[i]&~seen)
            if safe:x[p]=safe[0]
            risk=tuple(i for i in D[p] if i not in safe)
            if risk:
                score=sum((data[i]&~seen).bit_count() for i in risk)
                choices.append((not safe,score,p,safe,risk))
        choices.sort(reverse=True)
        if L and (not choices or not choices[0][0]):
            self.record(L,e,tuple(x))
            return
        if not L:
            env={p:d[0] for p,d in enumerate(D) if len(d)==1}
            if not self.bounds(seen,env,True)&self.q:return
        D=D.copy()
        for forced,score,p,safe,risk in choices:
            for i in risk:
                D[p]=(i,)
                self.search(e,D)
            if forced:return
            D[p]=safe

if __name__=='__main__':
    for t,refs,f in chain(triples(sys.argv[1:3]),triples174(sys.argv[3:])):
        w=Work()
        try:explore(t,Boundary(*model(f),w))
        except OverflowError as er:print('abstain',t,er,dict(w),flush=True)
