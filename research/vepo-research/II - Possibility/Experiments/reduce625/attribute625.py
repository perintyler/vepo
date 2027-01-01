from run625 import *
from pathlib import Path
def run():
    inv,K,laws,reward=instance621()
    expected=Fraction(next(t.split()[4] for t in Path(__file__).with_name('arc.log').read_text().splitlines() if t.startswith('model mixed 24 ')))
    for extra,system,lin,shrink in [(24,residual_search,True,True),(24,arc623,False,True),(24,arc623,True,False),(24,arc623,False,False),(16,arc623,True,True),(16,residual_search,True,True)]:
        gc.collect()
        config(extra,system,lin,shrink)
        w=Work()
        key=extra,system.__name__,lin,shrink
        try:obj,raw,x,actual=choose(inv,reward,work=w)
        except (OverflowError,Infeasible) as e:
            print('stop',*key,type(e).__name__,str(e),dict(w))
            continue
        assert obj==expected and all(satisfies(c,x) for c in inv.clauses)
        print('ok',*key,float(obj),len(actual),dict(w))
        print('model',*key,hex(sum(1<<j for j in x if x[j])))
if __name__=='__main__':run()
