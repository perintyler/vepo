from heapq import heappush,heappop
from unittest.mock import patch
from factored_spectrum import FactoredProof,FactoredSpectrum
from effect_spectrum import Budget
from nearest_reduce import members,elimination_order
from address823 import supports

def fill(rows,visible,expand,w,delay):
    adj=dict.fromkeys(set(map(abs,expand.values())),0)
    if len(adj)>16000:raise OverflowError('width')
    for r in rows:
        group=sum(1<<abs(t) for t in r)
        for j in map(abs,r):adj[j]|=group^(1<<j)
    version=dict.fromkeys(adj,0)
    todo=[]
    def update(i):
        bits=adj[i]
        n=bits.bit_count()
        w.charge('neighbors',n)
        missing=n*(n-1)-sum((adj[j]&bits).bit_count() for j in members(bits))
        assert missing>=0 and missing%2==0
        w.charge('heap',1,2000000)
        version[i]+=1
        heappush(todo,(missing//2+delay*(i in visible),n,int(i in visible),i,version[i]))
    for i in adj:update(i)
    seq=[]
    while todo:
        score,n,side,i,v=heappop(todo)
        if i not in adj or v!=version[i]:continue
        seq.append(i)
        w['width']=max(w['width'],n)
        near=adj.pop(i)
        affected=near
        for j in members(near):
            old=adj[j]
            new=(old|near)&~((1<<i)|(1<<j))
            if new&~old:affected|=new
            adj[j]=new
        for j in members(affected):update(j)
    assert set(seq)==set(version)
    return seq

def build(args,tag,cls=FactoredProof):
    with patch("factored_spectrum.elimination_order",fill if tag.startswith("fill") else elimination_order):
        return cls(*args,delay=int(tag[-1]))

def forecast(z,w):
    dom=supports(z,w)
    for p,mask in dom.items():
        if not p:continue
        op,x,y=z.nodes[p]
        if op!='power':w.charge('cells',mask.bit_count(),2000000)
        if op=='mul':w.charge('pairs',dom[x.proof].bit_count()*dom[y.proof].bit_count())
        if op=='add':w.charge('extend',sum(dom[a.proof].bit_count() for a in (x,y)))
    return [w['cells'],w['pairs']]

