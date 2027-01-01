from itertools import product,permutations,combinations
from random import Random
from collections import Counter
from fragments import compile_fragments,Frontier
from undo import History
C=Counter()
rng=Random(118)
def subsets(a):
    return [frozenset(s) for k in range(len(a)+1) for s in combinations(a,k)]
for n in range(1,5):
    all_jobs=frozenset(range(n))
    guards=[(None,None)]+[(None,i) for i in all_jobs]+[(i,None) for i in all_jobs]+list(combinations(range(n),2))
    family=product(guards,repeat=5 if n<=2 else 4) if n<=3 else [rng.choices(guards,k=5) for _ in range(160)]
    for atoms in family:
        h=History(n,atoms)
        for p in subsets(all_jobs):
            z=compile_fragments(h,p)
            outcomes=[]
            for s in subsets(p):
                actual=h.visible(all_jobs-s)
                assert actual==z.visible(s)
                outcomes.append(actual)
            support=[tuple(i in row for row in outcomes) for i in range(len(atoms))]
            ids=[i for i,b in enumerate(support) if any(b)]
            score=len(ids)
            for seq in permutations(ids):
                C.update(sequence=1);C[n]+=1
                if all(tuple(i for i in seq if i in row)==row for row in outcomes):
                    score=min(score,int(bool(seq))+sum(support[i]!=support[j] for i,j in zip(seq,seq[1:])))
            assert score==len(z.fragments)
            C.update(histories=1,masks=len(outcomes))
for _ in range(250):
    f=Frontier()
    seen=[]
    for i in range(60):
        x,y=rng.choices(range(6),k=2)
        f.push(x,y,i)
        seen.insert(0,(x,y,i))
        assert len(f.records)<=4
        for a,b in product(range(7),repeat=2):
            assert f.latest(a,b)==next((v for v in seen if v[0]!=b and v[1]!=a),None)
            C.update(queries=1)
print(C)
assert max(C[i] for i in range(1,5))<=2000000
