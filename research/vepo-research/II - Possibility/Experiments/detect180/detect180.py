from trial174 import *
from math import prod
from itertools import product,chain
from collections import defaultdict
from functools import reduce
from operator import and_
def reduced(sets,w):
    out=[]
    for x in sorted(set(sets),key=lambda x:(x.bit_count(),x)):
        w.charge('reduce',len(out))
        if x and not any(y&x==y for y in out):out.append(x)
    return tuple(out)
def hit(sets,w):
    @cache
    def go(R):
        w.charge('dp',1,20000)
        w.charge('stored',len(R),1000000)
        if not R:return 0,1,0
        out=None
        avoid=0
        for i in bits(R[0]):
            rest=[s&~avoid for s in R if not s&i]
            avoid|=i
            if 0 in rest:continue
            v,c,m=go(reduced(rest,w))
            if out is None or v+1<out[0]:out=v+1,c,m|i
            elif v+1==out[0]:out=v+1,c+out[1],min(m|i,out[2])
        return out
    try:return go(reduced(sets,w))
    finally:go.cache_clear()

def model(files):
    paths=sorted(set().union(*files))
    opts={p:list(dict.fromkeys(f.get(p,b'') for f in files)) for p in paths}
    inputs={p:[b for b in opts[p] if b] for p in paths if any(opts[p])}
    stats=Counter()
    calls=set()
    def hook(p,b,z):
        if p.startswith("crates/vepo-cli/") and files[2].get(p)==b:calls.add(z)
    ids,table=observe(inputs,stats,hook)
    paths={p:i for i,p in enumerate(paths)}
    target=tuple(v.index(files[2].get(p,b'')) for p,v in opts.items())
    rows={}
    roots=[]
    for name,j in sorted(ids.items()):
        r=rows[j]={}
        for p,values in table[j].items():
            data=dict(zip(inputs[p],values,strict=True))
            data[b'']=((),0)
            r[paths[p]]=tuple(data[b] for b in opts[p])
        if name in calls and any(v[target[p]][0] for p,v in r.items()):roots.append(j)
    return tuple(map(len,opts.values())),target,rows,roots

class Graph:
    def __init__(self,dims,target,rows,roots,w):
        self.dims,self.target,self.rows,self.roots,self.w=dims,target,rows,roots,w
        self.keep={}
        self.rev=defaultdict(list)
        self.events=defaultdict(int)
        self.q=union(roots)
        back=defaultdict(dict)
        for j,r in rows.items():
            for p,v in r.items():
                for i,k in combinations(range(len(v)),2):
                    if v[i]!=v[k]:self.events[p,i,k]|=j
                for i,(bag,arcs) in enumerate(v):
                    for b in bits(arcs):back[b].setdefault(p,[0]*len(v))[i]|=j
        for b,r in back.items():
            for p,v in r.items():
                self.rev[b].append((p,v,reduce(and_,v),union(v)))
    def bounds(self,seed,env,high):
        seen=todo=seed
        while todo:
            j=todo&-todo
            todo^=j
            self.w.charge('back',len(self.rev[j])+1)
            for p,v,lo,hi in self.rev[j]:
                z=v[env[p]] if p in env else hi if high else lo
                todo|=z&~seen
                seen|=z
        return seen
    def search(self,e,env):
        self.w.charge('nodes',1,100000)
        lo=self.bounds(self.events[e],env,False)
        L=lo&self.q
        if L and any(k&L==k for k in self.keep):return
        hi=self.bounds(self.events[e],env,True)
        H=hi&self.q
        if not H:return
        if H==L:
            self.w.charge('insert',1,100000)
            for k in list(self.keep):
                if L&k==L:del self.keep[k]
            self.keep[L]=e,tuple(env.get(p,v) for p,v in enumerate(self.target))
            return
        score=Counter()
        for j in bits(hi):
            self.w.charge('scores',len(self.rev[j])+1)
            for p,v,a,b in self.rev[j]:
                if p not in env and b&~(lo|a):score[p]+=(b&~(lo|a)).bit_count()
        assert score
        p=max(score,key=score.get)
        for i in range(self.dims[p]):
            env[p]=i
            self.search(e,env)
        del env[p]
    def build(self):
        tar=dict(enumerate(self.target))
        near=[]
        optimistic=[]
        for e,seed in self.events.items():
            p,i,k=e
            if tar[p] in (i,k):near.append(self.bounds(seed,tar,True)&self.q)
            optimistic.append(self.bounds(seed,{},True)&self.q)
        for e in sorted(self.events,key=lambda e:self.events[e].bit_count()):
            self.search(e,{e[0]:e[1]})
        return near,optimistic
    def verify(self):
        for roots,((p,i,k),x) in self.keep.items():
            assert x[p]==i
            seen=0
            for j,r in self.rows.items():
                if p in r and r[p][i]!=r[p][k]:seen|=j
            while True:
                prev=seen
                for j,r in self.rows.items():
                    if seen&j:continue
                    self.w.charge('replay',len(r)+1)
                    if any(v[x[path]][1]&seen for path,v in r.items()):seen|=j
                if seen==prev:break
            assert seen&self.q==roots
def explore(t,g):
    near,optimistic=g.build()
    g.verify()
    print('data',t,len(g.roots),prod(g.dims),len(g.events),len(g.keep),[m.bit_count() for m in sorted(g.keep,key=int.bit_count)][:10],dict(g.w),flush=True)
    print('kernel',t,json.dumps([g.roots,list(g.keep),near,optimistic],separators=(',',':')),flush=True)
    for label,R in [('all',list(g.keep)),('near',near),('may',optimistic)]:
        v,c,m=hit(R,g.w)
        assert all(m&x for x in R if x)
        print(label,t,v,c,sum(not m&x for x in g.keep),dict(g.w),flush=True)
if __name__=='__main__':
    for t,refs,f in chain(triples(sys.argv[1:3]),triples174(sys.argv[3:])):
        w=Work()
        try:explore(t,Graph(*model(f),w))
        except OverflowError as er:print('abstain',t,er,dict(w),flush=True)
