from ground620 import *
def solve():
    inv,K,active,laws,_=contract()
    H=inv.older|inv.newer
    rng=Random(614)
    signed={j:10000*rng.randint(-10,10) for j in sorted(H)}
    y={j for j in H if active[2][j]}
    n=inv.problem.a.total
    runs=[('lock',{},y,H-y),('base',{},(),()),('mixed',signed,(),()),('allnew',{},inv.newer,())]
    for tag,pay,on,off in runs:
        w=Work()
        try:
            obj,raw,x,actual=choose(inv,pay,on,off,work=w)
        except (Infeasible,OverflowError) as e:
            print('stop',tag,type(e).__name__,str(e),dict(w))
            if tag=='mixed' and isinstance(e,OverflowError):
                runs.extend([('off',signed,(),[1135]),('on',signed,[1135],())])
            continue
        mask=labels(K,x)
        assert all(satisfies(c,x) for c in inv.clauses)
        assert all(not mask[r[0]] or any(all(mask[i] for i in t) for t in S) for r,S in laws.items())
        print('score',tag,float(obj),float(raw/n),len(actual),len(actual^y),[mask[j] for j in [1096,1135,1139,1201,1242]],dict(w))
        print('model',tag,raw,str(obj),hex(sum(1<<j for j in x if x[j])))
if __name__=='__main__':solve()
