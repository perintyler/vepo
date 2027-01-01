from moves import *
def verify(f,result):
    path,lower,upper,pairs=result
    assert len(path)==f.n+1 and not path[0] and path[-1]==f.U
    assert all(not a&~b and (a^b).bit_count()==1 for a,b in zip(path,path[1:]))
    assert max(map(f.concrete,path))==upper
    C=discover(f.new)
    if not C:
        assert lower==0
        return
    for b in bits(C):
        p=C^b
        used={i for i,(a,n) in enumerate(zip(f.a,f.b)) if a&p and n&b}
        bound=len(used)
        for i,j in pairs.get(b,[]):
            assert i!=j and i not in used and j not in used
            assert f.a[i]&p and f.b[i]&f.a[j]&~C and f.b[j]&b
            used.update([i,j])
            bound+=1
        assert lower<=bound
def optimum(f):
    dp=[0]*(1<<f.n)
    for x in range(1,1<<f.n):
        dp[x]=max(f.cost(x),min(dp[x^b] for b in bits(x)))
    return dp[-1]
def random():
    rng=Random(11601)
    outcomes=Counter()
    for n in range(2,10):
        for _ in range(24):
            m=[rng.randrange(1<<n) for _ in range(8)]
            g=[]
            for v in m:
                guards=[0]+[j*s for j in labels(v) for s in (-1,1)]
                g.append([(rng.randrange(8),rng.choice(guards)) for _ in range(2)])
            f=Family(fixture=(g,m,n))
            t=Layout(f)
            result=t.solve()
            verify(f,result)
            p,lo,hi,_=result
            v=optimum(f)
            assert lo<=v<=hi
            outcomes[lo==v,hi==v]+=1
            y=improve(t,p) or p
            def val(seq):
                cost=list(map(f.cost,accumulate(seq,xor,initial=0)))
                return max(cost),sum(cost)
            order=[x^z for x,z in zip(p,p[1:])]
            variants=[]
            for i in range(n):
                for j in range(n):
                    z=order.copy()
                    z.insert(j,z.pop(i))
                    variants.append(val(z))
            assert val([x^z for x,z in zip(y,y[1:])])==min(variants)
    print(outcomes)
def trap():
    f=Family(fixture=([[(1,-1)],[]],[1,2],2))
    assert f.cost(1)==0 and f.cost(2)==1
    for n in range(1,6):
        p,b=1,2
        arcs=[(1,2)]
        for i in range(n):
            a=4<<(2*i)
            arcs.extend([(p,a),(a,a<<1),(a<<1,b)])
        f=Family(fixture=([[]]*len(arcs),[p|b for p,b in arcs],2*n+2))
        t=Layout(f)
        v,left,right=t.pack(3,2)
        assert v==1 and not any(a&b for i,a in left for j,b in right)
        assert min(f.cost(x) for x in range(1<<f.n) if x&3==1)==n+1
    print('trap ok')
if __name__=='__main__':
    random()
    trap()
    for tag in tags:
        f=Family(tag)
        t=Layout(f)
        p=t.bridge(t.U)
        y=improve(t,p) or p
        print(tag,t.evaluate(y),t.w)
