from detect180 import *
from collections import deque
class DD:
    def __init__(self,dims,w):
        self.nodes=[(len(dims),()),(len(dims),())]
        self.dims=dims
        self.unique={}
        self.ops={}
        self.w=w
    def make(self,p,kids):
        if len(set(kids))==1:return kids[0]
        key=p,kids
        if key not in self.unique:
            self.w.charge('diagram',1,150000)
            self.unique[key]=len(self.nodes)
            self.nodes.append(key)
        return self.unique[key]
    def op(self,a,b,either):
        if a>b:a,b=b,a
        if a==b:return a
        if a<2:return a if a==int(either) else b
        key=a,b,either
        if key in self.ops:return self.ops[key]
        p,x=self.nodes[a]
        q,y=self.nodes[b]
        s=min(p,q)
        z=self.make(s,tuple(self.op(x[i] if p==s else a,y[i] if q==s else b,either) for i in range(self.dims[s])))
        self.w.charge('apply',1,400000)
        self.ops[key]=z
        return z

class Symbolic(Graph):
    def make(self):
        self.d=DD(self.dims,self.w)
        edges=self.edges=defaultdict(list)
        for b,records in self.rev.items():
            for p,v,lo,hi in records:
                for j in bits(hi):
                    h=self.d.make(p,tuple(int(bool(a&j)) for a in v))
                    edges[b].append((j,h))
    def labels(self,event):
        p,i,k=event
        d=self.d
        active={j:1 for j in bits(self.events[event])}
        q=deque(active)
        done={}
        while q:
            j=q.popleft()
            mask=active[j]
            if mask==done.get(j):continue
            done[j]=mask
            self.w.charge('arcs',len(self.edges[j])+1)
            for u,g in self.edges[j]:
                old=active.get(u,0)
                if old==1:continue
                r,opts=d.nodes[g]
                guard=opts[i] if r==p else g
                val=d.op(old,d.op(mask,guard,False),True)
                if val!=old:
                    active[u]=val
                    if val==1:q.appendleft(u)
                    else:q.append(u)
        groups=Counter()
        for root in self.roots:
            if z:=active.get(root):groups[z]|=root
        return groups
    def refine(self,labels,e,env):
        self.w.charge('nodes',1,100000)
        self.w.charge('scan',len(labels)+len(self.keep))
        if not labels:return
        L=labels.get(1,0)
        if L and any(k&L==k for k in self.keep):return
        if len(labels)==1 and L:
            self.w.charge('insert',1,100000)
            for k in list(self.keep):
                if L&k==L:del self.keep[k]
            self.keep[L]=e,tuple(env.get(p,v) for p,v in enumerate(self.target))
            return
        ns=self.d.nodes
        p=min(ns[node][0] for node in labels)
        for i in range(self.dims[p]):
            nxt=Counter()
            for node,b in labels.items():
                q,v=ns[node]
                child=v[i] if p==q else node
                if child:nxt[child]|=b
            env[p]=i
            self.refine(nxt,e,env)
        del env[p]
    def search(self,e,env):
        if not hasattr(self,'d'):self.make()
        self.refine(self.labels(e),e,env)

if __name__=='__main__':
    for t,refs,f in chain(triples(sys.argv[1:3]),triples174(sys.argv[3:])):
        w=Work()
        try:explore(t,Symbolic(*model(f),w))
        except OverflowError as er:print('abstain',t,er,dict(w),flush=True)
