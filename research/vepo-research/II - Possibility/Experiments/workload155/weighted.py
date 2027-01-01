from policy import cases143,load,sha256
from atomic_orders import Groups,schedule,replay
from atomic_moves import profile,greedy,objective,improve
from migration_order import Scheduler,Budget
from order_blocks import Work
from candidates import corpus
from products import bits
from random import Random
from pathlib import Path
from collections import Counter
import sys,json,gc
D=Path(__file__).parent
def jobs(folders):
    records=load('sensitivity149','records')
    index=load('atomic148','cached')
    facts={tag:f for tag,f,_ in corpus()}
    for tag,_,x,y in cases143(folders):
        f=facts[tag]
        groups=Groups.compile(x,y)
        assert len(groups.paths)==f.n
        digits={p:i for i,p in enumerate(groups.paths)}
        idx={m:i for i,m in enumerate(groups.units)}
        held=[idx[sum(1<<digits[p] for p in batch)] for batch in index[tag]['batches']]
        groups.realize(held,f.a,f.b,index[tag]['plan']['misses'])
        cli,alluses=Counter(),Counter()
        names=set()
        for files in (x,y):
            for p,buf in files.items():
                if not buf:continue
                _,F,C=records[sha256(buf).hexdigest()]
                names.update(buf[a:b] for *_,a,b,impl in F)
                for *_,a,b,kind in C:
                    alluses[buf[a:b]]+=1
                    if p.startswith('crates/vepo-cli/'):cli[buf[a:b]]+=1
        names=sorted(names)
        assert len(names)==len(f.a)==index[tag]['observer']['roots']
        for mode in ('client','log'):
            weights=[int(n in cli) if mode=='client' else min(4,(1+alluses[n]).bit_length()) for n in names]
            a,b=[[u for u,m in zip(row,weights) for _ in range(m)] for row in [f.a,f.b]]
            yield tag,mode,f,groups,held,a,b,weights
def local(g,a,b,i):
    w=Work()
    budget=Budget()
    s=Scheduler(g.ids,a,b,budget)
    if i<2:q=greedy(s,[g.pred,g.succ][i],bool(i))
    else:
        rng=Random(15501+i-2)
        q=[]
        x=0
        while x!=s.universe:
            j=rng.choice([b for b in bits(s.universe^x) if not g.pred[b]&~x])
            x|=j
            q.append(j)
    curve=profile(s,q)
    start=objective(curve)
    stop='rounds'
    for step in range(80):
        if w['moves']+len(q)**2>2000000:
            stop='moves'
            break
        try:move=improve(g,s,q,curve,w)
        except OverflowError as e:
            stop=str(e)
            break
        if move is None:
            stop='local'
            break
        q,curve=move
    ids=[j.bit_length()-1 for j in q]
    assert g.repair(ids)==ids
    return dict(order=ids,start=start,score=objective(curve),end=stop,moves=w['moves'],terms=budget['work'])
def trial(g,f,a,b,held,weights):
    A,B,up,down=g.lift(a,b)
    work=Budget()
    s=Scheduler(g.ids,A,B,work)
    prev=objective(profile(s,[1<<i for i in held]))
    rows=[local(g,A,B,k) for k in range(5)]
    for row in rows:
        curve=profile(s,[1<<i for i in row['order']])
        g.realize(row['order'],a,b,curve)
        assert objective(curve)==row['score']
    out=dict(weight=sum(weights),held=prev,baseline=min(r['score'] for r in rows),starts=rows,varying=sum(bool(u) for u in a))
    try:r=schedule(g,A,B,up,down)
    except (OverflowError,ValueError) as e:
        return dict(out,error=str(e))
    out['solver']=r
    if r['status']=='certified':
        c=replay(g,up,down,r)
        val=c['peak'],c['total']
        assert val<=min(out['baseline'],prev)
        plan=r['plan']
        out['exact']=val
    else:
        plan=r['incumbent']
        assert r['lower']<=min(prev[0],out['baseline'][0])
    q=g.repair(plan['order'])
    z=plan['misses']
    g.realize(q,a,b,z)
    mask=sum(g.units[i] for i in q[:z.index(max(z))])
    from route_bounds import direct
    reads=direct(f,f.g,f.m,mask)
    assert sum(w for w,m in zip(weights,reads,strict=True) if mask&m and m&~mask)==max(z)
    return out
def run(folders):
    result={}
    for tag,mode,f,g,held,a,b,weights in jobs(folders):
        v=trial(g,f,a,b,held,weights)
        result[tag,mode]=v
        print(tag,mode,v['weight'],v['varying'],v['held'],v['baseline'],v.get('exact',v.get('error','open')),Counter(r['end'] for r in v['starts']),flush=True)
        gc.collect()
    (D/'weighted.json').write_text(json.dumps({t+'-'+m:v for (t,m),v in result.items()},sort_keys=True))
if __name__=='__main__':run(sys.argv[1:])
