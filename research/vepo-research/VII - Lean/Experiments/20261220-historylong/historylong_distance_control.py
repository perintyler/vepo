"""All allowable parent subsets in a fixed topological order."""
from itertools import product
from walk_local_control import distances


def schedules(d):
    fresh=list(range(100,100+d))
    options=[(i,j) for t,i in enumerate(fresh) for j in [0,1]+fresh[:t]]
    for bits in product([False,True],repeat=len(options)):
        yield fresh,[e for e,b in zip(options,bits) if b]


def chains(k):
    assert 3<=k<90
    path=[0,*range(2,k+1),1]
    old=list(zip(path,path[1:]))
    alt=[(2,k+1),(k+1,3)]
    return old+alt,[e for e in old if e!=(2,3)]+alt


def run(where,build=False):
    count=0
    h,g=chains(11)
    for d in range(4):
        for fresh,edges in schedules(d):
            for x in fresh+[0,1]:
                a,b=distances(h+edges,x),distances(g+edges,x)
                for i in fresh+[0]:
                    assert a.get(i)==b.get(i)
                    if i in a:
                        assert a[i]<=d
                assert (1 in a)==(1 in b)
                if a.get(1)!=b.get(1):
                    assert a[1]>=11 and b[1]==a[1]+1
                count+=1
    print(count,"distance comparisons, changes confined to endpoint among visible columns")
