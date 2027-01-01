from collections import Counter
def setup(m,k,r):
    n=min(1<<k,m*r+1)
    h=(n-1).bit_length()
    p=(k**3-1).bit_length()
    B=1<<p
    if m>=k*k or r<B or p>=k:
        return (min(n,(m-h+1)*r+1),h,0,1)
    a=m-p
    return B,p,a,min(1<<(k-p),1+r//((B+a-1)//a))
def test(m,k,r):
    B,p,a,L=setup(m,k,r)
    loads=Counter()
    state=0
    states=[]
    def rec(n,level,path,b,offset):
        nonlocal state
        if n==1:
            if a and b is None:
                return rec(L,0,path,offset,0)
            ans=("#",len(states))
            states.append(state)
            return ans
        if not a:
            i=next(i for i in range(m) if i not in path and loads[i]<r)
        elif b is None:i=level
        else:i=p+(b+level)%a
        assert i not in path
        loads[i]+=1
        j=n//2
        before=state>>i&1
        left=rec(j,level+1,path+(i,),b,offset)
        state^=1<<i
        right=rec(n-j,level+1,path+(i,),b,offset+j)
        return i,before,left,right
    tree=rec(B,0,(),None,0)
    assert len(states)==len(set(states))==B*L
    assert max(loads.values(),default=0)<=r
    assert sum(loads.values())==len(states)-1 and all(0<=i<m for i in loads)
    assert all((x^y).bit_count()==1 for x,y in zip(states,states[1:]))
    for j,s in enumerate(states):
        t=tree
        count=0
        while t[0]!="#":
            i,v,x,y=t
            count+=1
            t=x if s>>i&1==v else y
        assert t[1]==j and count<=k
    print(m,k,r,B*L,min(1<<k,m*r+1),"rotate" if a else "greedy")
cases=[(m,k,r) for k in range(1,8) for m in sorted({k,2*k,k*k}) for r in (1,2,5,128)]
cases.extend([(11,11,2048),(14,11,2048),(12,12,4096),(49,12,4096)])
units=sum((2*k+8)*setup(m,k,r)[0]*setup(m,k,r)[3] for m,k,r in cases)+20000
assert units<=750000
for case in cases:test(*case)
for k in (32,64,128,256,1024):
    for m in (k,2*k,k*k-1,k*k,1<<k):
        for r in (1,2,k**3,2*k**3,2**k//m,2**k):
            b,p,a,L=setup(m,k,r)
            n=min(1<<k,m*r+1)
            assert n>=b*L and k*b*L>=(k-6*k.bit_length()-3)*n
print("units",units)
