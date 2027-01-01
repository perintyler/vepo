"""Erase every occurrence of one separating cut after dropping one copy."""
from itertools import combinations


def run(where,build=False):
    total=loss=0
    for c in range(2,8):
        scores=list(range(2,2*c+1))
        for e in range(3):
            qs=[j for j in range(2,2*c) for _ in range(e+1)]
            for erased in combinations(range(len(qs)),e):
                obs={tuple(n<=j for i,j in enumerate(qs) if i not in erased) for n in scores}
                assert len(obs)==len(scores)
                total+=1
            for j in range(2,2*c):
                shortened=qs.copy()
                shortened.remove(j)
                assert shortened.count(j)==e
                assert all((j<=q)==(j+1<=q) for q in shortened if q!=j)
                loss+=1
    print(total,"erasure masks with recovery,",loss,"adjacent collisions after one omitted cut")
