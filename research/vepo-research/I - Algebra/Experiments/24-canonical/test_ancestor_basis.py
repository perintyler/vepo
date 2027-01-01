from collections import Counter
from fractions import Fraction as Q
from itertools import product, combinations, combinations_with_replacement
from math import inf
from random import Random
from ancestor_color import Oracle, World
from ancestor_basis import compile_table, observe, interior, grow


def verify(table, queries):
    signature, witnesses=compile_table(solver,table)
    stats['tables']+=1
    stats['columns']+=len(table)
    stats['retained']+=len(signature)
    for key,x in witnesses.items():
        assert sum(x)>=2 and observe(table,x)[1]==key
        assert observe(signature,x)==observe(table,x)
        stats['witnesses']+=1
    answers=[]
    for x in queries:
        best=None
        for key,row in sorted(table.items()):
            value=sum(cost for n,cost in zip(x,row) for _ in range(n))
            if value!=inf and (best is None or value<best[0]):
                best=value,key
        assert best==observe(signature,x),(table,signature,x,best)
        answers.append(best)
        stats['comparisons']+=1
    return tuple(signature.items()),tuple(answers)


def all_binary():
    # In two dimensions with entries in {0,1}, x=y is the only possible
    # strictly positive breakpoint. Two independent samples per open cone.
    queries=[(0,2),(2,0),(1,1),(1,2),(1,3),(2,1),(3,1)]
    signatures={}
    observations={}
    for n in (2,3):
        for cols in product(list(product((0,1,inf),repeat=2)),repeat=n):
            table=dict(enumerate(cols))
            sig,ans=verify(table,queries)
            assert observations.setdefault(ans,sig)==sig,(table,sig,ans)
            assert signatures.setdefault(sig,ans)==ans
    print('classes',len(signatures),'work',dict(stats),dict(solver.work))


def controls():
    qs=list(product(range(4),repeat=3))[1:]
    # The first candidate may vary inside a triangle with no change in winner.
    def example(tie):
        return {0:tie,1:(1,7,7),2:(7,1,7),3:(7,7,1)}
    sig,ans=verify(example((5,5,5)),qs)
    assert verify(example((4,5,6)),qs)==(sig,ans)
    assert verify(example((4,4,7)),qs)!=(sig,ans)
    # A coordinate can be unusable even though its distance was finite.
    for p in (1,2,inf):
        sig,_=verify({0:(1,p,1),1:(1,0,1)},qs)
        assert dict(sig)[0]==(1,inf,1)
    # A previously unavailable competitor activates after a forced zero.
    sig,_=verify({0:(2,1,2),1:(2,0,2),2:(1,inf,1)},qs)
    assert 0 not in dict(sig)
    rng=Random(69)
    for _ in range(120):
        table={i:tuple(rng.choice([1,2,3,inf]) for j in range(3)) for i in range(4)}
        verify(table,qs)
    for d in range(2,7):
        for _ in range(30):
            corners=[tuple(rng.randint(0,7)*2 for j in range(d)) for _ in range(d+1)]
            redundant=[tuple((a+b)//2 for a,b in zip(p,q)) for p,q in product(corners,repeat=2)]
            assert interior(corners)==interior(redundant[::-1])
    print('all',dict(stats),dict(solver.work))


def subsets(ids):
    for n in range(len(ids)+1):
        yield from combinations(ids,n)


def graph(x):
    g={v:[] for v in range(5)}
    for sink,profile in enumerate(((x,6-x),(1,5),(5,1))):
        for source,length in zip((3,4),profile):
            while length>1:
                nxt=len(g)
                g[source].append(nxt)
                g[nxt]=[]
                source=nxt
                length-=1
            g[source].append(sink)
    return g


def exact(g,inputs):
    world=World(g,dict.fromkeys(g,0))
    return dict(zip(sorted(g),zip(*(world.distances(i) for i in inputs))))


def run(oracle):
    canonical=[]
    checks=0
    for x in (2,3,4):
        g=graph(x)
        base=exact(g,[3,4])
        sig,wit=compile_table(oracle,base)
        assert sig[0]==(3,3)
        canonical.append(sig)
        for a in subsets(range(2)):
            first=grow(sig,100,a,2)
            for b in subsets(range(3)):
                # The second new ID interleaves old labels, testing rank ties.
                ids=[3,4,100,-1]
                graph2={**g,100:tuple(ids[i] for i in a),-1:tuple(ids[i] for i in b)}
                truth=exact(graph2,ids)
                result=grow(first,-1,b,3)
                for size in range(2,5):
                    for word in combinations_with_replacement(range(4),size):
                        answer=min((sum(col[i] for i in word),v) for v,col in truth.items())
                        expected=answer if answer[0]!=inf else None
                        assert observe(result,[word.count(i) for i in range(4)])==expected
                        checks+=1
    assert canonical[0]==canonical[1]==canonical[2]
    print('profiles',len(canonical),'columns',len(base),len(canonical[0]),
          'comparisons',checks,'solver calls',oracle.work['LP'])



def rational():
    table = {0:(2,3), 1:(1,4), 2:(4,1)}
    reduced, _ = compile_table(solver,table)
    assert reduced[0] == (Q(5,2), Q(5,2))
    assert compile_table(solver,reduced)[0] == reduced
    assert observe(reduced,(10**400,10**400)) == (5*10**400,0)
    assert grow({}, 7, [], 0) == {7:(0,)}
    assert compile_table(solver,{1:(inf,inf)}) == ({},{})
    for args in [(table,0,[],2),(table,5,[-1],2),(table,5,[],3)]:
        try:
            grow(*args)
        except ValueError:
            continue
        raise AssertionError(args)


if __name__ == '__main__':
    stats = Counter()
    solver = Oracle(3500)
    try:
        all_binary()
        controls()
        rational()
        run(solver)
    finally:
        solver.close()
