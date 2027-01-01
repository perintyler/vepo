"""Exact paired search on two five-site ID orders with different optimum depths."""
from functools import cache
from itertools import product
from range_order_control import answer


def family(ids):
    for a,b,c in product([None,2,3,4],[None,3,4],[None,4]):
        yield list(zip(ids,ids[1:]))+[(ids[i],ids[j]) for i,j in enumerate([a,b,c]) if j is not None]


def questions(ids):
    worlds=list(family(ids))
    tests=set()
    # All old prices are at most four by the consecutive path.
    # From length six onward the old winner beats the starting site.
    for x,y in product(ids,repeat=2):
        old=[answer(g,[x,y]) for g in worlds]
        for k in range(1,7):
            masks={}
            for i,(n,c) in enumerate(old):
                z=min((k,x),(n+1,c))[1]
                masks[z]=masks.get(z,0)|(1<<i)
            tests.add(tuple(sorted(masks.values())))
    return sorted(tests)


def game(ids):
    tests=questions(ids)
    all_graphs=(1<<24)-1
    selections=0

    @cache
    def splits(m):
        options={tuple(x&m for x in cut if x&m) for cut in tests}
        # A constant question can always be replaced by a refinement.
        return sorted((a for a in options if len(a)>1),key=lambda a:(-len(a),a)) or [(m,)]

    @cache
    def answers(left,right,k):
        nonlocal selections
        common=left&right
        if not common or left==right and left.bit_count()==1:
            return True
        if k==0:
            return False
        if left>right:
            return answers(right,left,k)
        for a,b in product(splits(left),splits(right)):
            selections+=1
            assert selections<500000
            if all(answers(x,y,k-1) for x,y in product(a,b) if x&y):
                return True
        return False

    k=4 if answers(all_graphs,all_graphs,4) else 5
    assert k==5 or not answers(all_graphs,all_graphs,3)
    # The uniform five-attempt upper bound is proved separately.
    return k,selections


def run(where,build=False):
    for ids,expected in [([2,3,0,1,4],5),([3,1,4,2,0],4)]:
        k,count=game(ids)
        assert k==expected
        print(ids,"small-game depth",k,"paired selections",count)
