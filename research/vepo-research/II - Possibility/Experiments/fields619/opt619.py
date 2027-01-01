from fields619 import *
from attached_inverse import satisfies
from random import Random

def problem(wide):
    inv,K,active,files,rows=load_fields()
    rules,stats=requests(K,rows,active,files,wide)
    clauses={c for r,prov in rules.items() for c in implications(K,r[0],prov)}
    inv.clauses+=sorted(clauses-set(inv.clauses))
    return inv,K,active,rules
def experiment():
    for wide in [False,True]:
        inv,K,active,rules=problem(wide)
        H=inv.older|inv.newer
        rng=Random(614)
        signed={j:10000*rng.randint(-10,10) for j in sorted(H)}
        y={j for j in H if active[2][j]}
        n=inv.problem.a.total
        for tag,pay,on,off in [('lock',{},y,H-y),('base',{},(),()),('mixed',signed,(),()),('allnew',{},inv.newer,())]:
            w=Work()
            try:
                obj,raw,x,actual=choose(inv,pay,on,off,work=w)
            except (Infeasible,OverflowError) as e:
                print('stop',wide,tag,type(e).__name__,str(e),dict(w))
                continue
            mask=labels(K,x)
            assert all(satisfies(c,x) for c in inv.clauses)
            assert all(not mask[r[0]] or any(mask[i] for i in heads) for r,heads in rules.items())
            print('score',wide,tag,float(obj),float(raw/n),len(actual),len(actual^y),dict(w))
            print('model',wide,tag,raw,str(obj),hex(sum(1<<j for j in x if x[j])))
if __name__=='__main__':experiment()
