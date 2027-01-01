"""Verdict coverage does not require one successful acquisition per obstruction."""
from historyfrontier_minimal_control import minimal
from historyfrontiertags_tags_control import code,subsets,product


def run(where,build=False):
    masks=list(map(frozenset,subsets(range(3))))
    all_keys=frozenset(range(3))
    count=0
    weaker=False
    for bad in subsets([i for i,x in enumerate(masks) if x]):
        order=lambda i,j:masks[i]<=masks[j]
        border=set(minimal(bad,order))
        for group in masks:
            base=code([group],[None],all_keys)
            missed={i for i in bad if code([group],[None],all_keys-masks[i])==base}
            assert bool(missed)==bool(missed&border)
            for support in subsets(list(bad)):
                observed=missed.intersection(support)
                local=not observed
                assert local==(not missed.intersection(minimal(support,order)))
                assert (local==(not missed))==(not border.intersection(missed) or bool(observed))
                if observed and not border.intersection(support):
                    weaker=True
                count+=1
    assert weaker
    print(count,"coverage verdicts including a nonminimal witness alone")
