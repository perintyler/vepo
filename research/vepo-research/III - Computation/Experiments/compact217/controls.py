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

run('singleton',{1:docs[1]},[1])
# synthetic scanner reads one byte per call, q=1, accepts a,b, rejects c.
group={0:b'ab',1:b'aa',2:b'ac'}
var=[1]
S=Writer(scope,var,True)
R=Reader(scope)
stream=[]
for t,(i,L) in enumerate([(1,[0]),(0,[1])]):
    g=render([(p,(1,0,0,0,7,1,-1)) for p in L])
    pkt=S.send(i,group[i]+b'\0',g+'\t1\t2\tclean')
    for n in range(len(pkt)):
        try:R.get(i,pkt[:n])
        except ValueError:continue
        raise AssertionError
    E,issue,_=R.get(i,pkt)
    stream.append(E)
assert stream[0] and stream[1]
# dropping first occurrence at invariant position loses shifted support for second demand
for keep in [True,False]:
    J=Join(group)
    for i,E in zip([1,0],stream):
        if i and not keep:continue
        J.add(dict(ok=True,i=i,issue='clean',row=render(E)))
    assert list(J.masks())[-1][1]==(3 if keep else 1)
# full binary templates AA, BB. AB combines legal individual leaves, no template
J=Join({0:b'aa',1:b'bb',2:b'ab'})
for i in (0,1):
    J.add(dict(ok=True,i=i,issue='clean',row=render([(p,(1,0,0,0,7+i,1,-1)) for p in (0,1)])))
assert [m for T,m in J.masks()]==[1,2]
assert all(any(m&4 for (q,p,u),m in J.cover.items() if p==k) for k in (0,1))
print('synthetic ok',total)
