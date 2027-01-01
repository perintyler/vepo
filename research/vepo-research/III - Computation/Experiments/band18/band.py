"""Verified batch product mask checks. Cost counters exclude the explicit oracle."""
from collections import Counter,defaultdict
from math import isqrt
from random import Random
import itertools

def split(a,b):
    while a<b:
        p=(b-a).bit_length()-1
        if a:p=min(p,(a&-a).bit_length()-1)
        length=1<<p
        yield a,length
        a+=length

def plan(src,mask,alternatives):
    n=len(src)
    assert len(mask)==n and all(1<<x & m for x,m in zip(src,mask))
    oracle=[]
    hits=[]
    c=Counter()
    groups=defaultdict(lambda:defaultdict(list))
    ranges=[]
    for index,edits in enumerate(alternatives):
        left=out=0
        prev=-1
        target=[]
        good=True
        for i,j,s in edits:
            assert prev<i and left<=i<=j<=n
            c['edits']+=1
            c['literal']+=len(s)
            target.extend(src[left:i])
            target.extend(s)
            shift=out-left
            if shift and i>left:
                c['runs']+=1
                c['run_positions']+=i-left
                ranges.append((shift,left,i))
                for a,b in split(left,i):
                    groups[a,b,shift//b][shift].append(index)
                    c['fragments']+=1
            out+=i-left
            for x in s:
                if not mask[out] & (1<<x):good=False
                out+=1
            left=j
            prev=i
        assert left==out
        target.extend(src[left:])
        assert len(target)==n
        oracle.append(all(1<<x & y for x,y in zip(target,mask)))
        hits.append(good)
    prev=None
    for d,l,r in sorted(ranges):
        if d!=prev:next_pos=0
        c['union']+=max(0,r-max(next_pos,l))
        next_pos=max(next_pos,r)
        prev=d
    W=c['literal']
    assert c['union']**2<=4*n*n*W
    sigma=max(src,default=0)+1
    for (a,b,k),by in groups.items():
        if len(by)<4:
            for d,owners in by.items():
                c['scalar_cap']+=b
                for i in range(a,a+b):
                    c['scalar']+=1
                    if not 1<<src[i] & mask[i+d]:
                        for v in owners:hits[v]=False
                        break
            continue
        lo=max(0,a+k*b)
        hi=min(n,a+(k+2)*b-1)
        width=(b.bit_length()+7)//8
        c['bins']+=1
        c['targets']+=len(by)
        c['packed_full_scan']+=b*len(by)
        c['digits']+=sigma*(b+hi-lo)
        c['operand_bytes']+=sigma*width*(b+hi-lo)
        c['calls']+=sigma
        for x in range(sigma):
            A=b''.join(int(z==x).to_bytes(width,'little') for z in reversed(src[a:a+b]))
            B=b''.join(int(m&(1<<x)==0).to_bytes(width,'little') for m in mask[lo:hi])
            product=int.from_bytes(A,'little')*int.from_bytes(B,'little')
            raw=product.to_bytes(width*(b+hi-lo),'little')
            for d,owners in by.items():
                pos=width*(a+d-lo+b-1)
                assert a+d>=lo and a+d+b<=hi
                if any(raw[pos:pos+width]):
                    for v in owners:hits[v]=False
    assert hits==oracle
    c['cases']=1
    c['outputs']=len(hits)
    c['logical']=len(hits)*n
    return hits,c

def reduction(A,B,C):
    N=len(A)
    b=isqrt(N-1)+1
    width=2*b
    skip=width*N
    packets=(N+b-1)//b
    n=1+2*skip*(packets+1)
    src=[0]*n
    mask=[3]*n
    for k in range(N):
        start=1+2*skip*(k//b)+2*(k%b)
        for i in range(N):
            src[start+i*width]=A[i][k]
            mask[start+skip+i*width]=1 if B[k][i] else 3
    edits=[]
    oracle=[]
    for d in range(1-N,N):
        shift=width*(N+d)
        script=[(0,1,[0]*(shift+1))]
        triangle=False
        for q in range(packets):
            for i in range(N):
                j=i+d
                if not 0<=j<N:continue
                if C[i][j]:
                    triangle|=any(A[i][k] and B[k][j] for k in range(q*b,min(N,(q+1)*b)))
                else:
                    p=1+2*skip*q+i*width
                    script.extend([(p,p+1,[0,src[p]]),(p+width-1,p+width,[])])
        script.append((n-shift,n,[]))
        edits.append(script)
        oracle.append(not triangle)
    actual,cost=plan(src,mask,edits)
    assert actual==oracle
    return n,cost

