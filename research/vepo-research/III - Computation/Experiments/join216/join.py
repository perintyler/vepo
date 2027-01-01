from collections import Counter,defaultdict
from bisect import bisect_left
from proof import norm

class Join:
    def __init__(self,docs):
        assert all(d and min(d)>0 and max(d)<128 for d in docs.values())
        assert len({(len(s),tuple(i for i,c in enumerate(s) if c==10)) for s in docs.values()})==1
        self.docs={i:s+b'\0' for i,s in docs.items()}
        self.all=sum(1<<i for i in docs)
        self.C=C=Counter()
        self.col={}
        self.var=[]
        for k,col in enumerate(zip(*self.docs.values(),strict=True)):
            C['build']+=len(col)
            if min(col)==max(col):continue
            masks={}
            for j,c in zip(docs,col,strict=True):
                masks[c]=masks.get(c,0)|(1<<j)
                C['build_masks']+=1
            self.col[k]=masks
            self.var.append(k)
        self.known={}
        self.sources=defaultdict(set)
        self.starts=defaultdict(set)
        self.cover={}
        self.slices={}
        self.reps={}
        self.clauses={}
    def apply(self,q,p,u,s):
        self.C['joins']+=1
        key=p,s
        if key not in self.slices:
            m=self.all
            for j,c in enumerate(s,p):
                self.C['inspect']+=1
                if j in self.col:
                    m&=self.col[j].get(c,0)
                    self.C['and']+=1
                elif self.constant[j]!=c:m=0
                if not m:break
            self.slices[key]=m
        self.cover[q,p,u]|=self.slices[key]
    def add(self,g,suppress=None):
        assert g['ok']
        i=g['i']
        self.constant=self.docs[i]
        W=[]
        for x in g['row'].split('\t')[0].split():
            if not x[0].isdigit():continue
            q,p,t,m,r,z,y,e=map(int,x.split(','))
            assert 0<=p<=t<=r<len(self.docs[i]) and (m>=0)==bool(y)
            v=t-p,m-p if m>=0 else -1,r-p,z,y,e
            s=self.docs[i][p:r+1]
            u=norm(q,v)
            W.append((q,p,u))
            self.C['seed']+=len(s)
            if (q,s)==suppress:continue
            if (q,s) in self.known:
                assert self.known[q,s]==v
                continue
            self.known[q,s]=v
            self.sources[q,u].add(s)
            for start in self.starts[q,u]:self.apply(q,start,u,s)
        assert W
        T=tuple(W)
        j=self.reps.setdefault(T,(g['issue'],i))
        assert j[0]==g['issue']
        if T in self.clauses:return
        keep=[]
        for q,p,u in dict.fromkeys(W):
            self.C['distinct']+=1
            k=bisect_left(self.var,p)
            if suppress is None and (k==len(self.var) or self.var[k]>p+u[2]):
                self.C['constant']+=1
                continue
            keep.append((q,p,u))
            if (q,p,u) in self.cover:continue
            self.cover[q,p,u]=0
            self.starts[q,u].add(p)
            for s in self.sources[q,u]:self.apply(q,p,u,s)
        self.clauses[T]=keep
    def masks(self):
        for T,L in self.clauses.items():
            m=self.all
            for key in L:
                m&=self.cover[key]
                self.C['meet']+=1
                if not m:break
            yield T,m
