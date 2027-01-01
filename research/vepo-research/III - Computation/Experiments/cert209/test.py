import sys,random,gzip,json
import scanner as ad
import cached,trimmed
from pathlib import Path
from collections import Counter,defaultdict
with gzip.open(Path(__file__).parent.parent/'split206'/'raw1.json.gz') as f:data=json.load(f)
docs=[s.encode() for s in data['samples']]
def parse(line):
    out=[]
    for word in line.split('\t')[0].split():
        if word[0].isdigit():
            q,p,t,m,r,z,y,e=map(int,word.split(','))
            out.append((q,p,t,m,r,ad.canon[z] if q<165 else z,y,e))
    return out
F=[parse(x) for x in data['forced']]
def walk(s,q,p):
    t,m,r,z,y,e=ad.walk(s,q,p,[])
    return q,p,t,m,r,ad.canon[z] if q<165 else z,y,e
pairs=ops=0
class Charge(Counter):
    def __setitem__(self,k,v):
        global ops
        if k in ('eq','intersect','cached'):
            ops+=1
            assert ops<=2000000
        super().__setitem__(k,v)
def verify(pivots,rows):
    global pairs
    n=len(rows)
    ids=list(range(n))
    cols=cached.Columns(ad,dict(enumerate(rows)))
    trim=trimmed.Columns(ad,dict(enumerate(rows)))
    cols.cost=Charge(cols.cost)
    trim.cost=Charge(trim.cost)
    blocks,words=ad.discover(rows)
    C=Counter()
    before=ad.work.copy()
    memo={}
    for i,src in enumerate(pivots):
        assert rows[i]==docs[src]
        scans=F[src]
        ad.phase='compile'
        nodes,root=ad.compile_guard(scans,blocks,C,True)
        ad.phase='masks'
        allkeys=cols.split(i,scans,ids)
        ad.phase='trim'
        hits=trim.split(i,scans,ids)[None]
        assert hits==allkeys[None]
        for j,s in enumerate(rows):
            pairs+=1
            assert pairs<=1000000
            ad.phase='scalar'
            k=None
            for h,old in enumerate(scans):
                q,p,t,m,r,z,y,e=old
                a=walk(s,q,p)
                if a!=old:
                    k=h,a
                    C['late' if a[4]>r else 'early' if a[4]<r else 'at']+=1
                    C['keyword']+=int(q>=165)
                    C['failure']+=int(a[6]==0 or y==0)
                    break
            assert allkeys[k]&(1<<j)
            ad.phase='memo'
            alt=None
            for h,old in enumerate(scans):
                q,p,t,m,r,z,y,e=old
                tag=q,p,r,s[p:r+1]
                memo[q,p,r,rows[i][p:r+1]]=old
                C['ranges']+=1
                if tag in memo:a=memo[tag]
                else:
                    a=walk(s,q,p)
                    if a[4]<=r:memo[tag]=a
                if old!=a:
                    alt=h,a
                    break
            assert alt==k
            u=root
            while u>1:
                b,d=nodes[u]
                u=d[words[j][b]]
                C['edges']+=1
            assert bool(u)==bool(hits&(1<<j))==(k is None)
            C['accepted']+=u
    print(n,len(pivots),ad.work-before,C,cols.cost,trim.cost,flush=True)
verify(list(range(64)),docs[:64])
for n in (67,105,98,62):
    G=[i for i in range(64,128) if len(docs[i])==n]
    verify(G,[docs[i] for i in G])
for i in (1,9,33,18):
    s=docs[i]
    rng=random.Random(209+i)
    rows=[s]
    allowed=[j for j,x in enumerate(s) if x!=10]
    for k in allowed:
        for x in [32,34,97,41,127]:
            if x!=s[k]:rows.append(s[:k]+bytes([x])+s[k+1:])
    for _ in range(256):
        a=bytearray(s)
        for k in rng.sample(allowed,rng.randint(2,8)):
            a[k]=rng.choice(b'1"er.ai )x-')
        rows.append(bytes(a))
    verify([i],rows)
print('pairs ops',pairs,ops,ad.work)
