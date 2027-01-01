"""All shortest orderings on small examples, with one-symbol deletions."""
from itertools import permutations
from historybranchjoint_word_control import joint,model,probes


def run(where,build=False):
    count=removed=0
    for n,i,w in probes(where,3):
        if n==1:
            continue
        graphs=[model(n,s) for s in range(2**n)]
        def alone(l):
            row=[joint(h,l) for h in graphs]
            return row.count(row[1<<i])==1
        for order in set(permutations(w)):
            assert alone(order)
            count+=1
        for k in range(len(w)):
            assert not alone(w[:k]+w[k+1:])
            removed+=1
    print(count,"shortest orderings,",removed,"failed deletions")
