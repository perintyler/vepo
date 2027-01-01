from cells import *
from collections import defaultdict
s6=(2,4,8,49)
s5=(4,59)
def extra3(pool,y):
    # Assume both empty answers can be supplied elsewhere.
    z=[s for s in (1,2,4,8,16,32,64) if pool&s]
    return int(all(bool(y&64)!=bool(s&64) for s in z))+int(all(not(y==s or (y|s)==65) for s in z))
def classify(c):
    unary=defaultdict(list)
    joint=[]
    for t,w in lo.items():
        if not finer(t,P):continue
        assert hi[t]>=w
        scope=[i for i,a in enumerate(t) if sum(bool(x&c[i]) for x in a)>1]
        if not scope:continue
        if len(scope)==1:unary[scope[0]].append((t[scope[0]],w))
        else:joint.append((t,w))
    assert sum(w for t,w in joint)==21
    assert all(t[6]==s6 and dominates(t[5],s5) for t,w in joint)
    assert unary[6]==[((2,61),1)]
    assert unary[3]==[((63,64),1)]
    assert 9 not in unary
    return unary
def solve(c,n):
    clauses=classify(c)
    cap=21
    anchor={}
    for i,d in enumerate(c):
        def cost(m):
            if i==3:return max(extra3(m,y) for y in bits(d))
            return score(clauses[i],d,m)
        v,m=min((cost(sum(p)),sum(p)) for p in combinations(bits(d),min(n,d.bit_count())))
        cap+=v
        anchor[i]=m
        if i==3 and n==1:assert m==1
    return cap,anchor
def simultaneous(c,n):
    # Relax actual pairings to every count distribution of n file-5 probes.
    u=classify(c)
    low5=minimize(u[5],c[5],n)[0]
    low6=minimize(u[6],c[6],n)[0]
    from itertools import combinations_with_replacement
    for row in combinations_with_replacement(bits(c[5]),n):
        possible=[]
        for x in bits(c[5]):
            group=next(t for t in s5 if t&x)
            if sum(bool(y&group) for y in row)>=4:continue
            loss=sum(w for part,w in u[5] if all(not t&x or not any(t&y for y in row) for t in part))
            possible.append(loss)
        assert possible and max(possible)>=low5
        assert low6==0 or n==1
    # For a singleton, toggle the singleton class 2 of partition (2,61);
    # the finer four-way group necessarily changes too.
    return low5,low6
def main():
    rel=hi.copy()
    assert all(hi.get(t,0)>=w for t,w in lo.items() if finer(t,P))
    assert sum(w for t,w in hi.items() if finer(t,P) and t!=P)==69
    assert sum(w for t,w in lo.items() if finer(t,P) and t!=P)==67
    assert {i for t in hi if not finer(t,P) and not finer(P,t) for i,col in enumerate(t) if not dominates(P[i],col)}=={9}
    assert all(t[9] in [(15,),(3,12)] for t in hi if not finer(t,P))
    assert sum(w for t,w in lo.items() if finer(t,P))==2334
    assert all(sum(not dominates(P[i],t[i]) for i in range(16))<=1 for t in hi if not finer(t,P))
    result=[]
    for c,w in categories():
        assert c[3]==127
        tests=[solve(c,n) for n in range(1,9)]
        cap=[s for s,a in tests]
        result.append((c,w,cap))
        print(w,cap,[(i,m) for i,m in tests[0][1].items() if not m&1])
    for n in range(1,8):print(n,simultaneous(result[0][0],n))
    print('cells',sum(w for c,w,z in result))
    for k in range(22,50):
        if any(min(z)>k for c,w,z in result):continue
        count=sum(w*next(i for i,x in enumerate(z,1) if x<=k) for c,w,z in result)
        print('k',k,count)
if __name__=='__main__':main()
