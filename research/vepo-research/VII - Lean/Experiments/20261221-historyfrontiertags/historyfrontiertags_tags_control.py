"""A union of successful groups decodes all ready requests."""
from itertools import product
from historyterminal_bit_control import subsets


def code(groups,status,passed):
    union=frozenset(x for group,tag in zip(groups,status,strict=True)
                    if tag is None and group<=passed for x in group)
    return tuple(status),union


def answers(groups,status,passed):
    return tuple(("failed",tag) if tag is not None else ("ready",group<=passed)
                 for group,tag in zip(groups,status,strict=True))


def run(where,build=False):
    masks=list(map(frozenset,subsets(range(3))))
    total=0
    for groups in product(masks,repeat=2):
        keys={}
        for status in product([None,"denied","busy"],repeat=2):
            for passed in masks:
                k=code(groups,status,passed)
                obs=answers(groups,status,passed)
                assert answers(groups,*k)==obs
                assert keys.setdefault(obs,k)==k
                total+=1
    print(total,"tagged states including overlaps and distinct failure payloads")
