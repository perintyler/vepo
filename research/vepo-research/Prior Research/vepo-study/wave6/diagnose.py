"""Enumerate subset-minimal explanations conditional on a bad endpoint per failure."""
from integrate import *
from itertools import combinations,product
from math import prod
def covers(edges):
    candidates={frozenset()}
    for edge in edges:
        expanded={c|{endpoint} for c in candidates for endpoint in edge}
        candidates={c for c in expanded if not any(d<c for d in expanded)}
    return sorted(map(sorted,candidates),key=lambda a:(len(a),a))
def explanations():
    out={}
    for c,record in read('cross')['summary'].items():
        edges=[('code/'+teams[i],'tests/'+teams[j])for i,row in enumerate(record['matrix'])for j,x in enumerate(row)if x=='-']
        answer=covers(edges)
        universe=sorted(set().union(*edges))
        oracle=[]
        for n in range(len(universe)+1):
            for group in combinations(universe,n):
                if all(set(group).intersection(e) for e in edges)and not any(set(p)<=set(group)for p in oracle):
                    oracle.append(list(group))
        assert answer==oracle
        out[c]=answer
    return out
if __name__=='__main__':
    v=explanations()
    print(v);save('explanations',v)
