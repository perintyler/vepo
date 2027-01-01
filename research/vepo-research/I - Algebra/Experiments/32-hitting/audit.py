from functools import cache
from collections import Counter
from pathlib import Path
import json
from solve import history, receive
from stream_unbounded import invariant
from run_git import answer


def test():
    g=history()
    stats=Counter()
    allpairs=[t for t in g.values() if len(t)==2]
    data=list(map(json.loads,Path(__file__).with_name('git.jsonl').read_text().splitlines()))[:-1]
    assert len(data)==len(allpairs)==106
    for j,(record,t) in enumerate(zip(data,allpairs,strict=True)):
        tips,old,k,lb,wire,cores,_=record
        assert list(t)==tips
        rows={}
        def fetch(v):
            rows[v]=g[v]
            return g[v]
        assert receive(bytes.fromhex(wire),t,(1,1),fetch,budget=k)==answer(g,t)
        assert len(rows)==k
        stats.update(dict(cases=1,reads=k,bytes=len(bytes.fromhex(wire))))
        if j<2:
            assert k==(58,68)[j]
            cores=[c for c in cores if len(c)==1]
        for c in cores:
            assert set(c)&rows.keys()
            assert not invariant([() if v in c else g[v] for v in range(len(g))],c,t)
            stats['checked']+=1
        if j<2:
            continue
        used=set()
        score=0
        for c in sorted(cores,key=len):
            if not used.intersection(c):
                score+=1
                used.update(c)
        assert score<=k
        if score==k:
            stats['packing']+=1
            continue

        @cache
        def dual(cs):
            stats['states']+=1
            assert stats['states']<40000
            if not cs:
                return 0
            if 0 in cs:
                return 9999
            chosen=min(cs,key=int.bit_count)
            bit=chosen&-chosen
            yes=1+dual(frozenset(c for c in cs if not c&bit))
            if chosen==bit:
                return yes
            return min(yes,dual(frozenset(c&~bit for c in cs)))
        assert dual(frozenset(sum(1<<x for x in c) for c in cores))==k
        dual.cache_clear()
        stats['binary']+=1
    print(dict(stats))


if __name__=='__main__':
    test()
