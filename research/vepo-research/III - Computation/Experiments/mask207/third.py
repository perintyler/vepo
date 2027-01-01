import sys,random,gzip,json
import scanner as ad
from pivot import Columns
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
def check(name,G):
    rng=random.Random(206)
    idx={j:i for i,j in enumerate(G)}
    blocks,words=ad.discover([docs[i] for i in G])
    A=Columns(ad,{i:docs[i] for i in G})
    B=Columns(ad,{i:docs[i] for i in G})
    C=Counter()
    cache={}
    base=ad.work.copy()
    def classify(i,j,start,method):
        ad.phase=method
        for k in range(start,len(F[i])):
            old=F[i][k]
            q,p,t,m,r,z,y,e=old
            if method=='memo':
                cache[q,p,r,docs[i][p:r+1]]=old
                key=q,p,r,docs[j][p:r+1]
                C['ranges']+=1
                C['slice']+=len(key[-1])
                if key[-1]==docs[i][p:r+1]:continue
                if key in cache:
                    C['hit']+=1
                    a=cache[key]
                else:
                    a=walk(docs[j],q,p)
                    if a[4]<=r:cache[key]=a
                    else:C['past']+=1
            else:a=walk(docs[j],q,p)
            if a!=old:return k,a
    groups=[(G,())]
    levels=[]
    while groups:
        new=[];level=[]
        for ids,prefix in groups:
            i=rng.choice(ids)
            level.append(i)
            assert F[i][:len(prefix)]==list(prefix)
            ad.phase='full'
            a=A.split(i,F[i],ids)
            ad.phase='inherit'
            b=B.split(i,F[i],ids,len(prefix))
            assert a==b
            ad.phase='guard'
            nodes,entry=ad.compile_guard(F[i],blocks,C,True)
            children=defaultdict(list)
            for j in ids:
                k=classify(i,j,0,'raw')
                assert classify(i,j,len(prefix),'suffix')==classify(i,j,len(prefix),'memo')==k
                assert b[k]&(1<<j)
                u=entry
                while u>1:
                    h,d=nodes[u]
                    u=d[words[idx[j]][h]]
                    C['edges']+=1
                assert bool(u)==(k is None)
                if k is not None:children[k].append(j)
            for (k,x),child in children.items():new.append((child,F[i][:k]+[x]))
        levels.append(level)
        groups=new
    print(name,levels,ad.work-base,C,'cache',len(cache))
    print('masks',A.cost,B.cost)
check('mixed',list(range(64)))
for n in (67,105,98,62):check(n,[i for i in range(64,128) if len(docs[i])==n])
# Stress artificial calls at observed entry states
ad.phase='stress'
sets=[{i:(b'1e+'+bytes([32+i])+b'..') for i in range(64)},
      {i:(b'..'+bytes([32+i])) for i in range(64)},
      {i:b'1'+bytes([32+i])+b'3' for i in range(64)},
      {i:b'1'*(i+1)+b' '*(63-i) for i in range(64)},
      {i:b'123' for i in range(64)}]
for docs in sets:
    M=Columns(ad,docs)
    C=Counter()
    for q in sorted({r[0] for v in F for r in v}):
        expected={i:walk(s,q,0) for i,s in docs.items()}
        for i in [0,1,63]:
            old=expected[i]
            z=M.split(i,[old],list(docs))
            for j,a in expected.items():
                assert z[None if a==old else (0,a)]&(1<<j)
                C.update(past=int(a[4]>old[4]),earlier=int(a[4]<old[4]),markbefore=int(0<=a[3]<a[4]),atend=int(a[3]==len(docs[j])),failed=int(a[3]<0),same=int(a==old),geometry=int(a[5]==old[5] and a[2:5]!=old[2:5]))
    print('stress',M.cost,C)
print('total',ad.work)
