from pathlib import Path
from hashlib import sha256
from upper369 import *
from detour import valid,FIRST,SECOND,route,Counter
from source_ordinal import quotient
from combine365 import guards,cycles,units
def logs(study,checksum,prefix):
    raw=(Path(__file__).parent.parent/study/'main.log').read_bytes()
    assert sha256(raw).hexdigest()==checksum
    return [row.split()[1:] for row in raw.decode().splitlines()if row.startswith(prefix)]
def pairs(rep):
    def decode(h):
        m=int(h,16);S={i for i in rep if m>>i&1}
        assert sum(1<<i for i in S)==m
        return S
    for i,row in enumerate(logs('gate364','2f81f2e36dc2a42551c0cda8ee4adde7fe45155d5a19ab34ab2cc2cbe048a46c','forced')):
        X=decode(row[-1]);yield 'gate364',i,(X,X|{k for k in rep if rep[k]in {952,1024}})
    for name,hash in [('combine365','8c7a15fbfc29285229136d5fc27dc6557a0f5e4b56a88faa9ab42f84c858f1c7'),('cycles368','aea9753c6613cc5ad50f3c6a242f67c0d96ba99b1c7143f4e4e71dd2ebc9d642')]:
        for i,pair in enumerate(logs(name,hash,'pair')):yield name,i,tuple(map(decode,pair))
    yield 'hard357',0,(FIRST,SECOND)
def run():
    V,C,rep,R,L=data()
    assert quotient(set(rep),C,Work())==(rep,R)
    P=plan(1534);H={abs(x)for t in P for x in t}
    assert len(H)==11 and {i for i in rep if rep[i]in H}==H
    def lift(A):return {i for i in rep if rep[i]in A}
    fixed=set();pools=[];best=0;w=Work()
    for name,j,(X,Y)in pairs(rep):
        A,B=[{rep[i]for i in S}for S in (X,Y)]
        assert lift(A)==X and lift(B)==Y and valid(X,C)and valid(Y,C)
        assert valid(A,R)and valid(B,R)
        must=set()
        for u,v in [(1024,952),(1616,1622)]:
            if {u,v}<=B-A:
                assert (-u,v)in R and breadth({u,v},L)>2
                M=units(R,{-u,v},w)
                assert M
                for x in M:
                    if all((abs(x)in S)!=(x>0)for S in (A,B)):must.add(abs(x))
        fixed|=must
        count=len(must)
        if name=='combine365'and j==0:
            for cycle in cycles:
                G=guards(R,L,cycle)
                assert set(cycle)<=B-A and all((abs(x)in S)!=(x>0)for x in G for S in (A,B))
                pool=set(map(abs,G))
                assert pool and not pool&must and all(not pool&q for q in pools)
                pools.append(pool);count+=1
        best=max(best,count)
        wk=Work()
        steps,size=route(A,B,L,R,P,HINTS,wk);w.charge('proof',wk['read'])
        seen=Counter();S=X
        for t in steps:
            move=lift(t)
            assert move and len({V[i-1]for i in move})<=2
            S=S^move;seen.update(move)
            w.charge('routes',len(C));assert valid(S,C)
        temp=seen.keys()-(X^Y)
        assert S==Y and must<=temp<=H and count<=len(temp)<=9
        assert all(seen[i]==1 for i in X^Y)and all(seen[i]==2 for i in temp)
        print(name,j,len(X^Y),len(steps),sorted(must),sorted(temp),flush=True)
    assert len(fixed)==9 and len(pools)==2 and all(H&p and not p&fixed for p in pools)
    print('lower',len(fixed)+len(pools),best,sorted(fixed),list(map(sorted,pools)),w)
if __name__=='__main__':run()
