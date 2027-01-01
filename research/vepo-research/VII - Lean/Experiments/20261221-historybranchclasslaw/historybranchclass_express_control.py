"""The complete equality relation of reduced winners is a single group partition."""
from historybranchclass_quiet_control import model,view,words,group


def partition(xs):
    labels={}
    return tuple(labels.setdefault(x,len(labels)) for x in xs)


def run(where,build=False):
    count=raw_changes=0
    for n in range(4):
        gs=[model(n,s) for s in range(2**n)]
        for w in words(n,4):
            g=group(n,w)
            bits=partition(not g&s for s in range(len(gs)))
            rows=[view(h,w) for h in gs]
            assert partition(z[2] for z in rows)==bits
            raw_changes+=int(partition(z[1] for z in rows)!=bits)
            count+=1
    assert raw_changes
    print(count,"partitions,",raw_changes,"differ for raw winners")
