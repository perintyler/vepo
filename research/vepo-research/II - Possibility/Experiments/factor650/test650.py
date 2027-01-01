from graph650 import *
from test649 import cases,exhaustive
def compare(n,args):
    w=Work()
    parts=pieces(*args,w)
    counts=Counter()
    for x,opt in exhaustive(n,*args):
        got=solve(parts,x,w)
        assert set(got)==set(opt),(args,x,got,opt)
        for k,node in got.items():
            assert node.ways==len(opt[k])
            assert {select(node,i) for i in range(node.ways)}==opt[k],(args,x,k)
        counts["inputs"]+=1
        counts["masks"]+=sum(v.ways for v in got.values())
        counts["components",len(parts) if parts is not None else -1]+=1
    return counts
if __name__=="__main__":
    K=[("P",(1,),2),("Q",(2,),1),("R",(2,),1),("Q",(3,),1),("R",(3,),1)]
    args=([],[(1,2),(3,)],{},K)
    print('control',compare(3,args))
    w=Work()
    got=solve(pieces(*args,w),{1:False,2:False,3:False},w)
    assert set(got)=={(2,2,4)} and select(got[2,2,4],0)=={2,3}
    # A strict local path advantage can become a tie.
    args=([],[(1,2),(3,)],{},[("Q",(1,),2),*K[1:]])
    print("tie",compare(3,args))
    got=solve(pieces(*args,w),{1:False,2:False,3:False},w)
    assert got[2,2,4].ways==2
    counts=Counter()
    for args in cases(5,1200):counts.update(compare(5,args))
    print('random',counts)
    for n in (3,8,1000):
        G=[(2*i+1,2*i+2) for i in range(n)]
        x={i:False for g in G for i in g}
        w=Work()
        K=[("one",(i,),1) for i in x]
        parts=pieces([],G,{},K,w)
        result=solve(parts,x,w)
        assert set(result)=={(n,1,n)}
        node=result[n,1,n]
        assert node.ways==2**n
        for t in [0,1,2**(n-1),2**n-1]:
            S=select(node,t)
            assert S=={2*i+1+((t>>i)&1) for i in range(n)}
        print('shared',n,node.ways.bit_length(),dict(w))
    for n in (8,14):
        G=[(2*i+1,2*i+2) for i in range(2*n)]
        x={i:False for g in G for i in g}
        K=[((i-1)%(2*n),(i,),1) for i in x]
        parts=pieces([],G,{},K,Work())
        for order in (parts,[a for pair in zip(parts[:n],parts[n:]) for a in pair]):
            w=Work()
            result=solve(order,x,w)
            assert set(result)=={(2*n,n,2*n)}
            node=result[2*n,n,2*n]
            assert node.ways==2**n
            for t in [0,1,2**n-1]:
                S=select(node,t)
                assert len(S)==2*n and len({(i-1)%(2*n) for i in S})==n
            print("order",n,node.ways,dict(w))
