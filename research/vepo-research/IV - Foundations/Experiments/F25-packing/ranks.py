from collections import Counter
from functools import cache
from itertools import accumulate

charged=Counter()
def tick(name):
    if charged.total()>=100000:
        raise RuntimeError
    charged[name]+=1

@cache
def R(t,g):
    tick("rank")
    if not t:
        return int(g>0)
    H=1<<(t-1)
    return max(R(t-1,i)+min(H,i+R(t-1,g-i)) for i in range(min(H,g)+1))

@cache
def U(t,k):
    tick("U")
    if k==1:
        return 1<<t
    if t<k-1:
        return 0
    return min((1<<t)//k,U(t-1,k)+U(t-1,k-1))

def rank_ok(t,x):
    return all(v<=R(t,j) for j,v in enumerate(accumulate(x),1))

def solve(t,x):
    if sum(x)>1<<t or x and x[0]>t+1:
        return False
    return branch(t,tuple(i for i in x if i>1))

@cache
def branch(t,x):
    tick("branch")
    if not x:
        return True
    if not rank_ok(t,x):
        return False
    H=1<<(t-1)
    def rec(idx,left,right):
        tick("split")
        if sum(left)>H or sum(right)>H:
            return False
        if idx==len(x):
            return solve(t-1,tuple(sorted(left,reverse=True))) and solve(t-1,tuple(sorted(right,reverse=True)))
        k=x[idx]
        if rec(idx+1,left+[1],right+[k-1]):
            return True
        if rec(idx+1,left+[k],right):
            return True
        return rec(idx+1,left,right+[k])
    return rec(0,[],[])


def parts(size,k):
    if size==0:
        yield ()
    for i in range(min(k,size),1,-1):
        for p in parts(size-i,i):
            yield (i,)+p


if __name__=="__main__":
    for t in range(1,10):
        vals=[0]
        while vals[-1]<1<<t:
            vals.append(R(t,len(vals)))
        diff=[b-a for a,b in zip(vals,vals[1:])]
        print("rank",t,diff,"concave",diff==sorted(diff,reverse=True))
        print("U violations",[k for k in range(2,t+2) if U(t,k)*k>R(t,U(t,k))])
    for t in range(1,6):
        for size in range(1,(1<<t)+1):
            for x in parts(size,t+1):
                tick("test")
                if rank_ok(t,x) and not solve(t,x):
                    print("failure",t,x,charged,charged.total())
                    raise SystemExit
        print("passed",t,charged,charged.total())

