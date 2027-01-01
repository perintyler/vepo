"""Apply distance-table canonicalization to sampled interfaces on pinned Git."""
from collections import Counter
from itertools import islice
import json
from math import inf
from random import Random
from ancestor_color import Oracle, World
from canonical import compile_table, observe
from git_replay import TIP, git


def reduce(table,stats):
    result={}
    for v,col in table.items():
        support=[i for i,d in enumerate(col) if d<inf]
        covered=set()
        if not support:
            continue
        for u,other in table.items():
            if u==v:
                continue
            strict=[]
            for i in support:
                stats['coordinate_tests']+=1
                if other[i]>col[i]:
                    break
                if other[i]<col[i]:
                    strict.append(i)
            else:
                covered.update(strict)
            if len(covered)==len(support):
                break
        else:
            result[v]=col
    return result


def experiment(solver,world,interface,rng):
    stats=Counter()
    rows=[world.distances(i) for i in interface]
    table=dict(zip(sorted(world.parents),zip(*rows)))
    stats['input_columns']=len(table)
    stats['input_finite']=sum(x<inf for col in table.values() for x in col)
    reduced=reduce(table,stats)
    stats['remaining']=len(reduced)
    before=solver.work['LP']
    compiled,witness=compile_table(solver,reduced)
    stats['LP']=solver.work['LP']-before
    stats['kept']=len(compiled)
    stats['kept_finite']=sum(x<inf for col in compiled.values() for x in col)
    stats['fractional']=sum(x!=inf and x.denominator!=1 for col in compiled.values() for x in col)
    # Query work for simple full scans, rejecting at first unavailable input.
    def query(columns,word,key):
        best=(inf,'')
        for v,col in columns.items():
            s=0
            for i in word:
                stats[key]+=1
                if col[i]==inf:
                    break
                s+=col[i]
            else:
                best=min(best,(s,v))
        return best
    for _ in range(200):
        word=rng.choices(range(len(interface)),k=rng.randint(2,12))
        assert query(table,word,'before')==query(reduced,word,'dominance')==query(compiled,word,'after')
    for key,word in witness.items():
        assert observe(table,word)[1]==key
    return stats


def main():
    data=git('rev-list','--parents','--topo-order','--max-count=5001',TIP)
    raw=[line.split() for line in data.decode().splitlines()]
    assert 0<len(raw)<=5000 and raw[0][0]==TIP
    # Convert digest labels to their ranks, retaining the same strict order.
    ranks={s:i for i,s in enumerate(sorted(row[0] for row in raw))}
    g={ranks[x]:tuple(ranks[p] for p in ps) for x,*ps in raw}
    world=World(g,dict.fromkeys(g,0))
    ids=list(g)
    samples=[ids[:4],ids[:16],[ids[i*(len(ids)-1)//7] for i in range(8)]]
    samples+=list(islice((p for p in g.values() if len(p)>1),4))
    rng=Random(193)
    solver=Oracle(1000)
    total=Counter()
    try:
        for sample in dict.fromkeys(tuple(sorted(set(s))) for s in samples):
            result=experiment(solver,world,sample,rng)
            print(sample,dict(result),flush=True)
            total.update(result)
        print(TIP,len(g),sum(len(p)>1 for p in g.values()),dict(total))
    finally:
        solver.close()


if __name__=='__main__':
    main()
