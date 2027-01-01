"""Verify the one-child score shift and ordered list, including ties and absence."""
from itertools import combinations,permutations
from forkexit_family_control import observe
from historydag_cut_control import distances


def dags():
    possible=list(combinations(range(4),2))
    for mask in range(1<<len(possible)):
        yield [e for i,e in enumerate(possible) if mask>>i&1]


def run(where,build=False):
    count=absent=0
    for h in dags():
        for x,y in permutations(range(4),2):
            if y in distances(h,x):
                continue
            target=observe(h,[x,y])[1]
            top,_,actual=observe(h+[(4,x)],[4,4,y])
            assert top==[4,y]
            assert actual==(None if target is None else (target[0]+1,target[1]))
            count+=1
            absent+=int(target is None)
    assert 0<absent<count
    print(count,"oriented score comparisons,",absent,"jointly absent")
