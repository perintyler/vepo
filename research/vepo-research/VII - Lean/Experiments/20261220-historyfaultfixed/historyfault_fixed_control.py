"""Try a common reply after removing one position from a fixed list."""
from itertools import product


def outputs(bits,f,e):
    for y in product([False,True,None],repeat=len(bits)):
        if y.count(None)<=e and sum(b is not None and a!=b for a,b in zip(bits,y))<=f:
            yield y


def run(where,build=False):
    for f,e in product(range(3),repeat=2):
        n=2*f+e+1
        for l in (n-1,n):
            common=set(outputs([False]*l,f,e)) & set(outputs([True]*l,f,e))
            assert bool(common)==(l<n)
    for length in [3,4]:
        wins=0
        for qs in product(range(4),repeat=length):
            def answers(q):
                return set(outputs([bool(q&mask) for mask in qs],0,1))
            wins+=answers(3).isdisjoint(answers(1)|answers(2))
        assert wins==(0 if length==3 else 6)
        print(length,"questions",wins,"working schedules")
