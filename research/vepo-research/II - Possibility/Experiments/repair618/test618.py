from core618 import *
from attached_inverse import satisfies
from retention_proof import cost
from random import Random

def prove():
    inv,K,rules,extra=load()
    n=inv.problem.a.total
    a,b,v=1601,1597,1879
    fee=Fraction(K[b][4]*(n-2*K[b][5]),n)
    z=SimpleNamespace(**vars(inv))
    z.clauses=inv.clauses+extra
    pair=(924,1591)
    V=sorted(inv.problem.a.source)
    tested=tuple(K[924][2:4]+K[1591][2:4])
    w=Work()
    answers=refuted(inv.clauses+[tuple(-t for t in K[a][2:4])],[tested+(j*sign,) for j in V for sign in [-1,1]],w)
    split=[j for j,f,g in zip(V,answers[::2],answers[1::2]) if f and g]
    print('split',split[:20],len(split),dict(w))
    for off in [(),(a,)]:
        try:
            val,_,x,actual=choose(inv,{},pair,off)
            print('pair',off,float(val),len(actual),[(j,K[j][:5]) for j in pair])
        except Infeasible:print('impossible',off)
    rng=Random(614)
    signed={j:10000*rng.randint(-10,10) for j in sorted(inv.older|inv.newer)}
    for name,reward,required,off in [('positive',{j:K[j][4] for j in inv.newer},(),()),('mixed',signed,(),()),('forced',signed,(a,),()),('omit',signed,(),(a,))]:
        sol=[]
        for theory,pay in [(z,reward),(inv,reward|{a:reward.get(a,0)-fee})]:
            w=Work()
            obj,raw,x,actual=choose(theory,pay,required,off,work=w)
            if a in actual:x[v]=True
            assert all(satisfies(c,x) for c in z.clauses)
            assert obj==Fraction(cost(K,n,x),n)-sum(reward.get(j,0) for j in actual)
            sol.append(obj)
            print(name,theory is inv,a in actual,float(obj),len(actual),w['lanes'])
        assert sol[0]==sol[1]
    # Removing a toggle direction, observing the switch or charging based on another bit.
    for title,F in [('fixed1',[(1,1,0)]),('fixed0',[(1,0,0)]),('seen',[(1,0,0),(1,1,1)]),('ok',[(1,0,0),(1,1,0)])]:
        before={(a,c):min(b for i,b,j in F if (i,j)==(a,c)) for a,b,c in F}
        after={(a,c):min(b for i,b,j in F if (i,j)==(a,c) and (not i or b)) for a,b,c in F if not a or b}
        assert ({key:v+key[0] for key,v in before.items()}==after)==(title=='ok')
        print(title,before,after)
    assert min(0,1-1.5)==-0.5 and min(0,1-1.5+1)==0
if __name__=='__main__':prove()
