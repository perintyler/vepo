from ground620 import *
import weighted_buckets as wb
from retention_proof import cost
from mixed_callers import choose
import gc
def layout(extra):
    def compute(variables,rows,work):
        graph={i:set() for i in variables}
        frequency=Counter()
        for row in rows:
            scope=set(map(abs,row))-{TRUE}
            frequency.update(map(abs,row))
            for t in scope:graph[t].update(scope-{t})
        order,widths=wb.min_fill(graph,work)
        work['width']=max(widths,default=0)
        stop=max(1,len(order)-work['width']-extra)
        order[stop-1:]=sorted(order[stop-1:],key=lambda t:(-frequency[t],t))
        work['suffix']=len(order)-stop+1
        return order,stop
    return compute
def instance621():
    inv,K,active,laws,_=contract()
    H=inv.older|inv.newer
    rng=Random(614)
    signed={j:10000*rng.randint(-10,10) for j in sorted(H)}
    return inv,K,laws,signed
def run(extras):
    inv,K,laws,signed=instance621()
    expected={}
    for extra in extras:
        wb.layout=layout(extra)
        for tag,pay in [('base',{}),('mixed',signed)]:
            gc.collect()
            w=Work()
            try:
                obj,raw,x,actual=choose(inv,pay,work=w)
            except (OverflowError,Infeasible) as e:
                print('stop',tag,extra,type(e).__name__,str(e),dict(w))
                continue
            mask=labels(K,x)
            assert all(satisfies(c,x) for c in inv.clauses)
            assert all(not mask[r[0]] or any(all(mask[i] for i in t) for t in S) for r,S in laws.items())
            assert expected.setdefault(tag,obj)==obj
            print('score',tag,extra,float(obj),float(raw/inv.problem.a.total),len(actual),dict(w))
            print('model',tag,extra,raw,str(obj),hex(sum(1<<j for j in x if x[j])))
if __name__=='__main__':run([8,24,56])
