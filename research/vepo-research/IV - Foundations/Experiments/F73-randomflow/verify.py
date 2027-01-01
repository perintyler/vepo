from itertools import product
from collections import Counter
from fractions import Fraction

charged=0
def charge(k):
    global charged
    assert charged+k<=120000
    charged+=k

def test(n,chords,q,M,policies):
    # base tree is a path, edge order fixes orientation
    E=[(i,i+1) for i in range(n-1)]+chords
    T=set(range(n-1))
    U=set(range(len(E)))
    d=len(chords)
    box=(2*M+1)**d
    charge(n*policies*box*(2*q+4))
    def reachable(a,R):
        paths={a:[]}
        for _ in range(n):
            for i in sorted(R):
                x,y=E[i]
                if x in paths and y not in paths:paths[y]=paths[x]+[(i,1)]
                if y in paths and x not in paths:paths[x]=paths[y]+[(i,-1)]
        return paths
    def route(f,a,b,R):
        delta=reachable(a,R)[b]
        for i,w in delta:f[i]+=w
        return delta
    def flow(vertex,z):
        f=[0]*(n-1)+list(z)
        route(f,0,vertex,T)
        for w,(a,b) in zip(z,chords):
            for i,sign in reachable(b,T)[a]:f[i]+=sign*w
        return f
    def select(policy,Z,R):
        key=policy+sum((i+1)*(w+7)**2 for i,w in Z)
        return sorted(R)[key%len(R)]
    def run(s,z,policy):
        f=flow(0,z)
        rep=0
        R=U.copy()
        Z=[]
        for _ in range(q):
            i=select(policy,Z,R)
            aft=R-{i}
            # use only the oracle's component to choose this destination
            C=reachable(s,aft)
            if rep not in C:
                new=min(C)
                route(f,rep,new,R)
                rep=new
            Z.append((i,f[i]))
            R=aft
        route(f,rep,s,R)
        final=tuple(f[n-1:])
        assert f==flow(s,final)
        assert all(abs(x-y)<=q+1 for x,y in zip(z,final))
        R=U.copy()
        for j,(i,v) in enumerate(Z):
            assert select(policy,Z[:j],R)==i and f[i]==v
            R.remove(i)
        return final,tuple(Z)
    worst=lost=0
    for s in range(n):
        for policy in range(policies):
            seen=set()
            real=Counter()
            fake=Counter()
            for z in product(range(-M,M+1),repeat=d):
                f=flow(s,z)
                R=U.copy()
                Z=[]
                for j in range(q):
                    i=select(policy,Z,R)
                    Z.append((i,f[i]))
                    R.remove(i)
                real[tuple(Z)]+=1
                end,t=run(s,z,policy)
                assert end not in seen
                seen.add(end)
                fake[t]+=1
            out=sum(any(abs(v)>M for v in z) for z in seen)
            tv=sum((real-fake).values())
            assert tv<=out<=box*min(1,Fraction(d*(q+1),M))
            worst=max(worst,tv)
            lost=max(lost,out)
    print(n,d,q,M,policies,box,Fraction(worst,box),Fraction(lost,box),charged)

test(6,[],4,1,6)
test(5,[(4,0)],2,10,6)
test(5,[(4,0)],2,50,4)
test(5,[(4,0),(1,3)],3,3,6)
test(4,[(3,0),(0,2),(1,3)],3,2,4)

