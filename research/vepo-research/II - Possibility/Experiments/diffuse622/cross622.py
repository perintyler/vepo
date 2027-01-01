from run622 import *
from both622 import engine
def signed_case(extra,limit,s):
    install(s,extra,limit)
    policy.search=engine(s)
    inv,K,laws,reward=instance621()
    w=Work()
    try:
        obj,raw,x,actual=choose(inv,reward,work=w)
    except (OverflowError,Infeasible) as e:
        print('stop',extra,limit,s,type(e).__name__,str(e),dict(w))
        return
    mask=labels(K,x)
    assert all(satisfies(c,x) for c in inv.clauses)
    assert all(not mask[r[0]] or any(all(mask[i] for i in t) for t in S) for r,S in laws.items())
    print('score',extra,limit,s,float(obj),float(raw/inv.problem.a.total),len(actual),dict(w))
    print('model',extra,limit,s,raw,str(obj),hex(sum(1<<j for j in x if x[j])))
if __name__=='__main__':
    for e,l in [(48,14),(56,18)]:
        for s in [4,0]:
            gc.collect()
            signed_case(e,l,s)
