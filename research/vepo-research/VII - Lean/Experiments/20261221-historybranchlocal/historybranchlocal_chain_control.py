"""Check inclusion intervals on direct fixed-extension replies."""
from itertools import product,combinations_with_replacement,combinations
from historybranchjoint_pair_control import joint,model,words,bits


def required(s,t):
    return (s^t).bit_count()==1 or bool(s&~t and t&~s)


def checks(n):
    for s,t in product(range(2**n),repeat=2):
        if required(s,t):
            yield s,t


def run(where,build=False):
    count=0
    n=3
    gs=[model(n,t) for t in range(8)]
    chains=[(s,u,t) for s,u,t in product(range(8),repeat=3) if not (s&~u or u&~t)]
    for w in words(n,3):
        row=[joint(h,w) for h in gs]
        for s,u,t in chains:
            for a,b,c in [(row[s],row[u],row[t]),(row[s][1],row[u][1],row[t][1])]:
                assert a!=c or a==b
                count+=1
    print(count,"comparable triples")
