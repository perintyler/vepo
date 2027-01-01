"""Validate the two-parent promise and conditional two-edge test for every labeling."""
from itertools import permutations
from historytwoparents_game_control import family,answer
from historyunknown_raw_control import emit


def run(where,build=False):
    keys=[(x,y,3+int(x<y)) for x,y in permutations(range(5),2)]
    qs=dict(zip(keys,emit(where,keys),strict=True))
    trials=0
    for ids in permutations(range(5)):
        a,b,c,d,e=ids
        for g in family(ids):
            assert all(sum(i==x for i,j in g)<=2 for x in ids)
            if (b,d) not in g:
                z=answer(g+qs[a,d,3+int(a<d)],[a,100])[1]
                assert (z==d)==((a,c) in g or (a,d) in g)
                trials+=1
    assert trials==1920
    print(trials,"pooled tests across all ID orders")
