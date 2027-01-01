from fast651 import *
from test649 import cases,exhaustive
def compare(n,args):
    w=Work()
    parts=pieces(*args,w)
    small,H,N=index(parts,w)
    counts=Counter()
    for x,opt in exhaustive(n,*args):
        got=read(small,{i:x[i] for i in N},w)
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

