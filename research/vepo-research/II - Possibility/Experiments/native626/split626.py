from probe626 import *
def split():
    inv,K,D,W,best,x,evaluate,n=controls()
    V=inv.problem.a.source
    attained=[]
    for t in [735,-735]:
        for extra in [16,24,8,0]:
            gc.collect()
            w=Work()
            config(extra,arc623)
            try:
                value,y=mixed_callers.optimize(V,inv.clauses+[(t,)],list(D.values()),list(W.values()),w)
            except OverflowError as exc:
                print('stop',t,extra,str(exc),dict(w))
                continue
            except (Infeasible,arc623.Infeasible):
                print('infeasible',t)
                attained.append(None)
                break
            assert evaluate(y)==value and y[abs(t)]==(t>0) and value<=best
            attained.append(value)
            print('branch',t,extra,(best-value)/n,dict(w))
            print('model',t,value,hex(sum(1<<i for i in y if y[i])))
            break
    if len(attained)==2:
        assert max(v for v in attained if v is not None)==best
        print('exact')
if __name__=='__main__':split()
