from collections import Counter
from itertools import combinations, permutations
from pathlib import Path
import json

from row_hint import certify, encode, receive


def visible(g,tips,selected):
    queue = list(tips)
    seen = set(queue)
    opened = {}
    for x in queue:
        if x in selected:
            opened[x] = g[x]
            for y in g[x]:
                if y not in seen:
                    seen.add(y)
                    queue.append(y)
    return opened, seen - opened.keys()


def minimum_hit(cores,best,tick):
    """A feasible best gives the initial upper bound."""
    forced = frozenset(next(iter(c)) for c in cores if len(c)==1)
    rank = lambda c: (len(c),tuple(sorted(c)))
    rest = sorted([c for c in cores if c.isdisjoint(forced)],key=rank)
    preferred = best

    def branch(needed, chosen):
        nonlocal best
        tick()
        if len(chosen)>=len(best):
            return
        if not needed:
            best=chosen
            return
        used=set()
        lower=len(chosen)
        for c in needed:
            if c.isdisjoint(used):
                lower+=1
                if lower>=len(best):
                    return
                used.update(c)
        freq=Counter(x for c in needed for x in c)
        for x in sorted(needed[0], key=lambda x:(-freq[x], x not in preferred, x)):
            branch([c for c in needed if x not in c],chosen|{x})
            if len(best)==lower:
                break

    branch(rest,forced)
    return best


class Limit(Exception):
    pass


def solve(g,tips,best,stats):
    allrows,_=visible(g,tips,g)
    universe=frozenset(allrows)
    cache={}
    cores=[]
    local=Counter()
    def tick():
        if local['nodes']>=30000 or stats['nodes']>=500000:
            raise Limit
        local['nodes']+=1
        stats['nodes']+=1
    def ok(selected):
        if selected not in cache:
            known,pending=visible(g,tips,selected)
            n=len(known)+len(pending)
            if local['calls']>=2500 or stats['calls']>=50000 or stats['vertices']+n>8000000:
                raise Limit
            local['calls']+=1
            stats['calls']+=1
            stats['vertices']+=n
            cache[selected]=certify(known,tips,(1,1)) is not None
        return cache[selected]

    best=frozenset(best)
    assert best<=universe
    lower=0
    try:
        assert ok(best)
        for x in sorted(best):
            if not ok(universe-{x}):
                cores.append(frozenset([x]))
                lower+=1
        stats['essential']+=lower
        while True:
            near=minimum_hit(cores,best,tick)
            lower=len(near)
            if lower==len(best) or ok(near):
                return near,cores,lower,local
            # The missing frontier alone still permits the same bad completion.
            _,pending=visible(g,tips,near)
            core=frozenset(pending)
            assert core and not ok(universe-core)
            for x in sorted(core,key=lambda x:(x in best, x)):
                if not ok(universe-(core-{x})):
                    core=core-{x}
            assert core not in cores and core&best and core.isdisjoint(near)
            cores.append(core)
    except Limit:
        stats['limited']+=1
        return best,cores,lower,local


def tiny():
    stats=Counter()
    for n in range(2,5):
        arcs=[(i,j) for i in range(n) for j in range(i)]
        for edges in range(1<<len(arcs)):
            g={v:tuple(w for j,(u,w) in enumerate(arcs) if v==u and edges>>j&1) for v in range(n)}
            for tips in permutations(g,2):
                actual,_=visible(g,tips,g)
                optimum,cores,lb,_=solve(g,tips,actual,stats)
                good=[]
                failures=[]
                for k in range(len(actual)+1):
                    for choice in combinations(actual,k):
                        rows={x:g[x] for x in choice}
                        sub,pending=visible(g,tips,choice)
                        cert=certify(rows,tips,(1,1))
                        assert cert==certify(sub,tips,(1,1))
                        if cert is not None:
                            assert all(set(choice)&c for c in cores)
                            good.append(k)
                        else:
                            failures.append(frozenset(actual)-set(choice))
                            assert certify({v:ps for v,ps in actual.items() if v not in pending},tips,(1,1)) is None
                        stats['choices']+=1
                for c in failures:
                    if not any(d<c for d in failures):
                        assert c==visible(g,tips,actual.keys()-c)[1]
                        stats['critical']+=1
                assert min(good)==lb==len(optimum)
                stats['instances']+=1
    print(dict(stats))


def history():
    from git_replay import git,TIP
    raw=[r.split() for r in git('rev-list','--parents','--topo-order',TIP).decode().splitlines()]
    ids={x:i for i,x in enumerate(sorted(r[0] for r in raw))}
    return {ids[x]:tuple(ids[y] for y in ps) for x,*ps in raw}


def run():
    g=history()
    pairs=[ps for ps in g.values() if len(ps)==2]
    stats=Counter()
    wire=Path(__file__).parent.parent/'30-reader'/'wire.txt'
    for line,tips in zip(wire.read_text().splitlines(),pairs):
        a,b,n,k,h=line.split()
        assert tips==(int(a),int(b))
        rows={}
        def read(x):
            rows[x]=g[x]
            return g[x]
        expected=receive(bytes.fromhex(h),tips,(1,1),read,budget=int(k))
        assert expected and len(rows)==int(k)
        solution,cores,lb,local=solve(g,tips,rows,stats)
        frame=encode(tips,{v:g[v] for v in solution})
        assert receive(frame,tips,(1,1),g.__getitem__,budget=len(solution))==expected
        stats.update(dict(cases=1,exact=lb==len(solution),original=int(k),kept=len(solution),
                          lower=lb,bytes=len(frame),improved=int(k)>len(solution),cores=len(cores)))
        print(json.dumps([tips,int(k),len(solution),lb,frame.hex(),[sorted(c) for c in cores],local]))
    print(json.dumps(stats))


if __name__=='__main__':
    import sys
    (tiny if len(sys.argv)==1 else run)()
