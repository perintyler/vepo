from collections import Counter
from itertools import combinations, permutations, product
from random import Random
from build import run
from offset import candidates, place, ordered


def tiny():
    tested=accepted=0
    for data in product(range(2),repeat=6):
        ref=(1,4)
        hits=candidates(data,[data[:3],data[3:]])
        possible=set()
        stable=set()
        for names in permutations(range(6)):
            if tuple(data[i] for i in names)!=data:
                continue
            tested+=1
            if all(names.index(c-1)+1==names.index(c)==names.index(c+1)-1 for c in ref):
                accepted+=1
                possible.add(names.index(1))
                if names.index(1)<names.index(4):
                    stable.add(names.index(1))
        assert stable==set(ordered(hits,0))
        assert possible=={p for p in hits[0] if place([[p],hits[1]])}
    print('assignments',tested,'successes',accepted)


def sat(cnf,n):
    return any(all(any((x>0)==a[abs(x)-1] for x in row) for row in cnf)
               for a in product((True,False),repeat=n))


def reductions():
    rng=Random(675)
    stats=Counter()
    # All nonempty subsets of four signed unit clauses. Includes contradictions.
    formulas=[[list([x]) for x in group] for k in range(1,5)
              for group in combinations((-1,1,-2,2),k)]
    for _ in range(120):
        formulas.append([[rng.choice([-1,1])*rng.randint(1,3)
                          for _ in range(rng.randint(1,3))]
                         for _ in range(rng.randint(1,6))])
    for cnf in formulas:
        yes,fixed=run(cnf)
        assert yes==sat(cnf,3)
        assert not fixed or yes
        stats[yes,fixed]+=1
    print('formulas',len(formulas),dict(stats))

if __name__=='__main__':
    tiny()
    reductions()
