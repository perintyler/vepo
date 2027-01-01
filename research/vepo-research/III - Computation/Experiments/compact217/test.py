import sys,gzip,json,random
from pathlib import Path
from collections import Counter
from proof import Proof,norm
from join import Join
print(sys.version)
X=Path(__file__).parent
with gzip.open(X.parent/'split206'/'raw1.json.gz') as f:d=json.load(f)
docs=[s.encode() for s in d['samples']]
with gzip.open(X.parent/'leaf215'/'payload1.json.gz') as f:payload=json.load(f)
assert payload['entries'][:64]==d['samples'][:64]
def rec(i):
    a=d['forced'][i]
    return dict(ok=True,i=i,row=a,issue=a.split('\t')[-1])

from codec import *
import zlib,bz2,lzma
print(zlib.ZLIB_RUNTIME_VERSION)
scope=b'fixed-scope-0001'
total=Counter()
def measure(stream):
    a=b''.join(stream)
    total['input']+=len(a)
    assert total['input']<10000000
    z=zlib.compressobj(9)
    parts=[z.compress(p)+z.flush(zlib.Z_SYNC_FLUSH) for p in stream]
    parts[-1]+=z.flush()
    assert zlib.decompress(b''.join(parts))==a
    def sizes(x):
        return [len(x),len(zlib.compress(x,9)),len(bz2.compress(x)),len(lzma.compress(x,preset=3))]
    return [sum(z) for z in zip(*map(sizes,stream))],sizes(a),sum(map(len,parts))
def run(name,group,P):
    J=Join(group)
    B=Join(group)
    V=J.var
    mask=enc(len(J.docs[P[0]]))+sum(1<<k for k in V).to_bytes((len(J.docs[P[0]])+7)//8,'little')
    M=[Writer(scope,V,c) for c in (False,True)]
    R=[Reader(scope) for _ in M]
    data=[[],[],[]]
    m=[]
    accepted={}
    for t,i in enumerate(P):
        total['frames']+=1
        assert total['frames']<=100
        g=rec(i)
        row=g['row']
        f=scope+pack([t,i])+row.encode()
        data[0].append(enc(len(f))+f)
        J.add(g)
        m.append(list(events(row)))
        for k,(w,r) in enumerate(zip(M,R)):
            packet=w.send(i,J.docs[i],row)
            data[k+1].append(packet)
            for j,x in [(i,packet[:-1]),(i,packet+b'a'),(i+1,packet),(i,packet.replace(scope,b'X'*16))]+([(i,data[k+1][0])] if t else []):
                try:r.get(j,x)
                except ValueError:pass
                else:raise AssertionError
            if t:
                try:Reader(scope).get(i,packet)
                except ValueError:pass
                else:raise AssertionError
            E,issue,counts=r.get(i,packet)
            assert issue==g['issue']
            h=row.split('\t')
            assert counts==[int(h[1]),*map(int,h[2].split(','))]
            if not k:assert E==m[-1]
            else:
                accepted[i]=[(q,p,norm(q,u)) for p,(q,*u) in E]
                if E:B.add(dict(g,row=render(E)))
                assert B.known==J.known
                assert set(B.cover)==set(J.cover) and B.cover==J.cover
        for w,j in zip(m,P):
            req=[(q,p,norm(q,u)) for p,(q,*u) in w]
            truth=J.all
            for key in req:truth&=J.cover.get(key,J.all)
            pred=B.all
            for key in accepted[j]:pred&=B.cover.get(key,B.all)
            total['trials']+=len(group)
            assert total['trials']<=500000
            assert truth==pred
    print(name,len(group),P,'mask',len(mask),'work',[w.C for w in M])
    for k,F in enumerate(data):
        print(k,list(map(len,F)),measure(F))
panel=dict(enumerate(docs[:64]))
run('live',panel,[1,2,4,5])
run('reverse',panel,[5,4,2,1])

for n in [67,105,98,62]:
    group={j:docs[j] for j in range(64,128) if len(docs[j])==n}
    run(str(n),group,list(group)[:8])
# exactly at and immediately following every inspected stop
D=dict(panel)
for i in [1,2,4,5]:
    for w in d['forced'][i].split('\t')[0].split():
        if not w[0].isdigit():continue
        r=int(w.split(',')[4])
        for j in [r,r+1]:
            if j<len(docs[i]) and docs[i][j]!=10:
                D[len(D)]=docs[i][:j]+b'!'+docs[i][j+1:]
run('lookahead',D,[1,2,4,5])

print(total)
