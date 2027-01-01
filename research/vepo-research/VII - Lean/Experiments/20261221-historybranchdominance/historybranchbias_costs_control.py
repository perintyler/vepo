"""Compare the cost condition directly with the parent predicate."""
from historybranchbias_lists_control import families,choices,append,distances,favors


def run(where,build=False):
    count=0
    for n,bits,g in families(4):
        for ps in choices(n):
            for p in (ps,ps+ps,list(reversed(ps))):
                d=distances(append(n,g,p),n+2)
                assert (0 in d and 1 in d and d[1]<d[0])==favors(p)
                count+=1
    print(count,"cost predicates")
