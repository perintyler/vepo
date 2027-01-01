from reg_run624 import *
import forced624
def score(module,limit):
    inv,K,laws,reward=instance621()
    setup(limit)
    policy.search=module.search
    w=Work()
    try:
        obj,raw,x,actual=choose(inv,reward,work=w)
    except (OverflowError,Infeasible) as e:
        print('stop',module.__name__,limit,type(e).__name__,str(e),dict(w))
        return
    mask=labels(K,x)
    assert all(satisfies(c,x) for c in inv.clauses)
    assert all(not mask[r[0]] or any(all(mask[i] for i in t) for t in S) for r,S in laws.items())
    print('score',module.__name__,limit,float(obj),float(raw/inv.problem.a.total),len(actual),dict(w))
    print('model',module.__name__,limit,raw,str(obj),hex(sum(1<<j for j in x if x[j])))
    return obj
if __name__=='__main__':
    for limit in [8,4,1]:
        for module in [regret624,forced624]:
            gc.collect()
            if score(module,limit) is not None:break
