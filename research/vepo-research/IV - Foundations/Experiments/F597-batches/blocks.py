from collections import Counter
from itertools import islice
def gray(n):
    for i in range(1,n):
        yield (i&-i).bit_length()-1
def words(bits,r,p):
    # F595, choose any legal address count
    d=bits-p
    n=min(r,1<<p)
    assert d>0
    L=min(1<<d,1+r//((n+d-1)//d))
    for j in range(n):
        if j:yield d+(j&-j).bit_length()-1
        if r<=1<<p:yield from range(d)
        else:
            for i in gray(L):yield (i+j)%d
def walks(b,q,r,kind,p,s):
    # q sites beyond first wave. Each yielded triple is a leading toggle,
    # the second-wave positions and a stream of local toggles.
    if kind=="mixed":
        B=1<<p
        M=b+q-p
        # L changes. Tail digits cost at most floor(L/2^b) per block.
        L=min((1<<(2*b-p))-1, r*(1<<b)//(((B+M-1)//M)*(1<<b)+B))
        for j in range(B):
            order=[p+(j+i)%M for i in range(b)]
            second=[i for i in order if i>=b]
            second+=list(islice((i for i in range(b,b+q) if i not in second),b-len(second)))
            order+=sorted((set(range(p,b))|set(second))-set(order))
            yield (None if not j else (j&-j).bit_length()-1),second,(order[i] for i in gray(L+1))
        return
    head=[None]+list(words(b,r,p))
    P=len(head)
    for j,x in enumerate(head):
        if kind=="sweep":
            pos=[b+i%q for i in range(j*b,min(q*r,(j+1)*b))]
            yield x,pos,iter(pos)
        elif kind=="own":
            if (j+1)*b>q:break
            pos=list(range(b+j*b,b+(j+1)*b))
            yield x,pos,(pos[i] for i in words(b,r,p))
        elif kind=="reuse":
            T=min(P,q*r//(b*b))
            if j>=T:break
            R=r//((T*b+q-1)//q)
            pos=[b+(j*b+i)%q for i in range(b)]
            yield x,pos,(pos[i] for i in words(b,R,p))
        else:
            assert kind=="pad"
            pos=list(range(b+j*s,b+(j+1)*s))
            z=b+P*s+(j//b)*(b-s)
            pos+=list(range(z,z+b-s))
            yield x,pos,(pos[i] for i in words(b,r,b-s))
def test(case):
    b,q,r,kind,p,s=case
    loads=Counter()
    state=0
    book={}
    seen=set()
    for i,pos,steps in walks(*case):
        if i is not None:
            assert i<b
            loads[i]+=1
            state^=1<<i
        assert len(pos)<=b and all(b<=x<q+b for x in pos)
        for x in [None,*steps]:
            if x is not None:
                loads[x]+=1
                state^=1<<x
            first=state% (1<<b)
            assert book.setdefault(first,pos)==pos
            key=first,tuple(state>>i&1 for i in pos)
            assert key not in seen
            seen.add(key)
    assert sum(loads.values())==len(seen)-1 and max(loads.values())<=r
    u=min((b+q)*r+1,min(b*r+1,1<<b)**2)
    assert len(seen)<=u
    print(case,len(seen),u,max(loads.values()))
cases=[(5,8,1,"sweep",0,0),(6,9,4,"sweep",2,0),(6,48,4,"own",2,0),
       (6,10,64,"mixed",4,0),(6,8,210,"mixed",4,0),
       (6,18,52,"reuse",2,0),(6,64,18,"reuse",2,0),
       (6,278,24,"pad",2,4),(6,225,60,"pad",2,3)]
units=20000+sum((2*b+10)*min((b+q)*r+1,min(b*r+1,1<<b)**2) for b,q,r,*_ in cases)
assert units*3<=1500000
for case in cases:test(case)
print("units",units)
