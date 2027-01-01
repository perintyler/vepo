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
def check(name,L,seeds):
    print(name,len(L),len(seeds))
    S={}
    for i,q,p,v in seeds:S[q,suffix[i][p]]=v
    before=ad.work['all']
    k=0
    for i,q,p,v in L:
        key=q,suffix[i][p]
        charge()
        if key not in S:
            k+=1
            S[key]=invoke(i,q,p)
        assert S[key]==v
    print('suffix',k,ad.work['all']-before,len(S))
    for mode in ['offset','shift']:
        t=Trie(mode)
        seen=set()
        def key(i,q,p,v):
            charge(1+v[2])
            return t.key(q,p),docs[i][p:p+1+v[2]]
        for i,q,p,v in seeds:
            t.put(i,q,p,v)
            seen.add(key(i,q,p,v))
        start=len(seen)
        for i,q,p,v in L:
            assert t.get(i,q,p)==v
            seen.add(key(i,q,p,v))
        assert t.C['calls']==len(seen)-start
        print(mode,t.C)
check('full',queries,[])
check('negative',[r for r in queries if len(docs[r[0]])==68],[])
check('long',[r for r in queries if len(docs[r[0]])==563],[])
check('seeded',queries,[v for v in queries if v[0] in (1,7,35,23)])
print('all',ops,calls,ad.work)
