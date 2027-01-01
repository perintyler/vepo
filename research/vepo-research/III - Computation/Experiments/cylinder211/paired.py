import sys,gzip,json
from pathlib import Path
from collections import Counter
import scanner as ad
X=Path(__file__).parent
with gzip.open(X.parent/'split206'/'raw1.json.gz') as f:ref=json.load(f)
docs=[x.encode()+b'\0' for x in ref['samples']]
ops=calls=0
def charge(n=1):
    global ops
    ops+=n
    assert ops<=5000000
def parts(row):
    for w in row.split('\t')[0].split():
        if w[0].isdigit():
            q,p,t,m,r,z,y,e=map(int,w.split(','))
            yield (q,p,t-p,m-p if m>=0 else -1,r-p,z,y,e)
def invoke(i,q,p):
    global calls
    calls+=1
    assert calls<=1000000
    t,m,r,z,y,e=ad.walk(docs[i][:-1],q,p,[])
    return t-p,m-p if m>=0 else -1,r-p,z,y,e
class Trie:
    def __init__(self,mode):
        self.mode=mode
        self.root={}
        self.C=Counter()
    def key(self,q,p):
        return q if self.mode=='shift' else (q,p)
    def put(self,i,q,p,v):
        a=self.root.setdefault(self.key(q,p),{})
        for j in range(p,p+v[2]+1):
            charge()
            self.C['put']+=1
            assert None not in a
            ch=docs[i][j]
            if ch not in a:self.C['edges']+=1;a[ch]={}
            a=a[ch]
        if not a:
            a[None]=v
            self.C['leaves']+=1
        assert a=={None:v}
    def get(self,i,q,p):
        a=self.root.get(self.key(q,p))
        j=p
        while a is not None and None not in a:
            charge()
            self.C['read']+=1
            a=a.get(docs[i][j])
            j+=1
        if a is not None:return a[None]
        self.C['calls']+=1
        before=ad.work['all']
        v=invoke(i,q,p)
        self.C['steps']+=ad.work['all']-before
        self.put(i,q,p,v)
        return v
# exact suffix via immutable cons identities
suffix=[]
intern={}
for s in docs:
    out=[0]*(len(s)+1)
    for j in reversed(range(len(s))):
        charge()
        out[j]=intern.setdefault((s[j],out[j+1]),len(intern)+1)
    suffix.append(out)
print('suffix build',ops,len(intern))
queries=[]
for family in ['native','forced']:
    for i,row in enumerate(ref[family]):
        for q,p,*v in parts(row):
            u=invoke(i,q,p)
            assert tuple(v)==u,(i,q,p,v,u)
            queries.append((i,q,p,u))
print('queries',len(queries),ad.work)
# Concatenate docs with repeated NUL and sort all cyclically bounded starts by doubling.
import itertools
S=b''.join(docs)
N=len(S)
starts=list(itertools.accumulate([0]+list(map(len,docs))))
rank=list(S)
k=1
while True:
    keys=[(rank[i],rank[i+k] if i+k<N else -1) for i in range(N)]
    charge(N)
    sa=sorted(range(N),key=keys.__getitem__)
    rank[sa[0]]=0
    for j in range(1,N):
        rank[sa[j]]=rank[sa[j-1]]+(keys[sa[j-1]]!=keys[sa[j]])
    if rank[sa[-1]]==N-1:break
    k*=2
print('rank',k,ops)
lcp=[0]*N
z=0
compares=0
for i in range(N):
    r=rank[i]
    if not r:
        z=0
        continue
    j=sa[r-1]
    while i+z<N and j+z<N:
        charge()
        compares+=1
        if S[i+z]!=S[j+z]:break
        z+=1
    lcp[r]=z
    z=max(0,z-1)
print('lcp comparisons',compares,'sum',sum(lcp))
def evaluate(L,seed,ordered=None):
    before=ad.work.copy()
    table={}
    C=Counter()
    def assign(i,q,p,u):
        pos=rank[starts[i]+p]
        left=right=pos
        while left and lcp[left]>u[2]:left-=1
        while right+1<N and lcp[right+1]>u[2]:right+=1
        charge(2*(right-left+1))
        C['expand']+=right-left
        for a in range(left,right+1):
            assert (q,a) not in table
            table[q,a]=u
        C['leaves']+=1
    for part,items in (ordered or [('seed',seed),('input',L)]):
        for i,q,p,u in items:
            key=q,rank[starts[i]+p]
            charge()
            C['lookup']+=1
            if key not in table:
                if part=='input':
                    C['fresh']+=1
                    v=invoke(i,q,p)
                else:v=u
                assign(i,q,p,v)
            assert table[key]==u
    print('index',C,len(table),ad.work-before)
evaluate(queries,[])
evaluate(queries,[v for v in queries if v[0] in (1,7,35,23)])
# Actual pivot routing order against all active group members and unresolved shadow rows.
with gzip.open(X.parent/'live210'/'payload2.json.gz') as f:d=json.load(f)
assert d['entries'][:64]==ref['samples'][:64]
live={i for i in range(64) if i%3}
cold=set(range(64))-live
a=Trie('shift')
b=Trie('offset')
seed=[]
L=[]
ordered=[]
for m,t,r,groups,pivots,new in d['plans']:
    if m!='eager':continue
    H={}
    ordered.append(('seed',[]))
    for i in pivots:
        for q,p,*u in parts(ref['forced'][i]):
            u=tuple(u)
            seed.append((i,q,p,u))
            ordered[-1][1].append(seed[-1])
            a.put(i,q,p,u)
            b.put(i,q,p,u)
    ordered.append(('input',[]))
    for i,G in zip(pivots,groups):
        for j in G+sorted(cold):
            for q,p,*u in parts(ref['forced'][i]):
                v=invoke(j,q,p)
                L.append((j,q,p,v))
                ordered[-1][1].append(L[-1])
                assert a.get(j,q,p)==b.get(j,q,p)==v
                def normalized(t):
                    x=list(t)
                    if q<165:x[3]=ad.canon[x[3]]
                    return x
                if normalized(v)!=normalized(u):break
            else:cold.discard(j)
print('live',len(L),len(seed),len(cold),a.C,b.C)
evaluate(L,seed)
evaluate(L,seed,ordered)
print('all',ops,calls,ad.work)
