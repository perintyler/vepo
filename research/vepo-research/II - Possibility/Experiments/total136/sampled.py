from complete import *
from migration_order import Scheduler,Budget
from migration_check import verify
import ast
def reference(f):
    # Evaluate each order as intervals of root miss positions.
    best=None
    for p in permutations(bits(f.U)):
        pos={j:i for i,j in enumerate(p)}
        starts=[0]*f.n
        for a,b in zip(f.a,f.b):
            if a:
                starts[min(pos[j] for j in bits(a))]+=1
                starts[max(pos[j] for j in bits(b))]-=1
        values=list(accumulate(starts))
        target=(max(values),sum(values))
        if not best or target<best:best=target
    return best
def test():
    rng=Random(13601)
    stats=Counter()
    for n in range(2,8):
        for _ in range(14):
            m=[rng.randrange(1<<n) for i in range(7)]
            g=[[(rng.randrange(7),rng.choice([0]+[j*s for j in labels(v) for s in (-1,1)])) for i in range(2)] for v in m]
            f=Family(fixture=(g,m,n))
            p=Scheduler(list(range(n)),f.a,f.b,Budget()).solve()
            if p['lower']!=p['upper'] or not p['core']:continue
            L=p['upper']
            if any(sum(c)!=1<<(f.U&~(rel[0]|rel[1])).bit_count() for b,rel,c in boundary(f,p,L,Counter())):continue
            val,peak,_=optimize(f,p,L,Counter(),False)
            high,cost=reference(f)
            assert high==L and val<=cost and peak>=L
            if peak==L:
                assert val==cost
            stats['certified' if peak==L else 'gap']+=1
            stats['orders']+=factorial(n)
    print('tiny',stats)
def recheck():
    rows=Path(__file__).with_name('first.log').read_text().splitlines()
    for score,witness in zip(rows[::2],rows[1::2]):
        tag=score.split()[1]
        if tag in ("402","513","604","615"):continue
        p=plan(tag)
        f,_,L=get(tag)
        order=[1<<(v-1) for v in ast.literal_eval(witness.split(' ',2)[-1])]
        paths=sorted(p['order'])
        vals=list(map(f.cost,accumulate(order,or_,initial=0)))
        new=dict(p,order=[paths[j.bit_length()-1] for j in order],misses=vals)
        v=verify(paths,f.a,f.b,new,Budget().charge)
        assert f.concrete(v)==L and sum(vals)==int(score.split()[2])
        step=5 if tag=="021" else 1
        assert list(map(f.concrete,list(accumulate(order,or_,initial=0))[::step]))==vals[::step]
        print(tag,sum(vals),f.d.visits,flush=True)
if __name__=='__main__':

    recheck()
