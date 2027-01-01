from itertools import product
from math import comb
import sys

left=300000
def pay(n):
    global left
    assert 0<=n<=left
    left-=n

def record(x,m):
    return (m,tuple(i for i in range(4) if i & (~m)==x))

def truth(stream):
    pay(1)
    return all(a==b or set(a[1]).isdisjoint(b[1]) for i,a in enumerate(stream) for b in stream[:i])

def collect(stream,code,key,branch=False):
    pay(1+sum(len(x) for m,x in stream))
    mem=set()
    for m,xs in stream:
        for x in xs:
            k,v=key[x],code[m]
            if not branch and any(j==k and w!=v for j,w in mem):return None
            mem.add((k,v))
    return mem

def answer(mem,target,code,key):
    m,xs=target
    pay(1+len(xs))
    return all(not any(j==key[x] and code[m]!=w for j,w in mem) for x in xs)

print(sys.version)
records=[record(x,m) for m in range(4) for x in range(4) if not x&m]
exact=tuple(range(4))
codes=[(0,i,j,i^j) for i,j in product(exact,repeat=2)]
pay(4*len(codes)+4)
assert len(records)==9
for x in exact:
    for y in exact:
        if x!=y:assert sum(c[x]==c[y] for c in codes)==4
for length in (2,3):
    hist=[0]*17
    accept=0
    for stream in product(records,repeat=length):
        valid=truth(stream)
        accept+=valid
        assert valid==(collect(stream,exact,exact)!=None)
        err=sum((collect(stream,c,exact)!=None)!=valid for c in codes)
        assert err<=4 and (not valid or not err)
        hist[err]+=1
    print('final',length,'legal',accept,'errors over 16',hist,'charged',300000-left)

joint=[0]*17
base_n=0
for prefix in product(records,repeat=2):
    if not truth(prefix):continue
    base_n+=1
    target=[truth((*prefix,x)) for x in records]
    bad=[0]*9
    anybad=0
    for c in codes:
        mem=collect(prefix,c,exact,True)
        fail=[a!=answer(mem,x,c,exact) for a,x in zip(target,records)]
        assert all(not(a and f) for a,f in zip(target,fail))
        anybad+=any(fail)
        for i,f in enumerate(fail):bad[i]+=f
    assert max(bad)<=4
    joint[anybad]+=1
print('branch legal bases',base_n,'joint errors over 16',joint)
single=record(0,0)
for q in (1,2,3):
    wrong=0
    for c in codes:
        mem=collect([single],c,exact,True)
        wrong+=any(answer(mem,record(0,m),c,exact) for m in range(1,q+1))
    assert wrong==[4,7,10][q-1]
    print('singleton probe count',q,'joint error',wrong,'of 16')

# Two possible endpoint identifications. The prefix is legal.
legal=[single,record(2,1)]
assert truth(legal)
for k in [(0,0,2,3),(0,1,0,3)]:
    pay(4)
    mem=collect(legal,exact,k,True)
    active=[answer(mem,x,exact,k) for x in records]
    expected=[truth((*legal,x)) for x in records]
    assert all(e or not a for a,e in zip(active,expected))
    print('key',k,'legal rejection',collect(legal,exact,k)==None,'branch false rejections',sum(a!=e for a,e in zip(active,expected)))
# Codes table stored explicitly as two bits per entry. Exact cell mapping implicit.
print('raw table bits',len(codes)*4*2,'selector bits',4,'flat occupancy and code bits',4*3,'exact state upper with rejection bit',1+4*3)
print('partial-map index bits including absorbing rejection',((1+4)**4).bit_length())
print('charges',300000-left)

