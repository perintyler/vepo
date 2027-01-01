from ast import literal_eval
from fractions import Fraction as F
from itertools import combinations
from math import comb
from collections import Counter

def distinct(row):
    return len({tuple((x&r).bit_count()%2 for r in row) for x in range(16)})==16

valid={t for t in combinations(range(1,16),4) if distinct(t)}
def check(A):
    while A:
        i=max(range(len(A)),key=lambda i:A[i][i])
        if A[i][i]<=0:
            assert not any(any(row) for row in A)
            break
        rest=[j for j in range(len(A)) if j!=i]
        A=[[A[j][k]-A[i][j]*A[i][k]/A[i][i] for k in rest] for j in rest]

hist=Counter()
for line in open('solutions.txt'):
    v,S,q=literal_eval(line)
    v=F(v)
    weights={i:F(t) for i,t in q}
    assert sum(weights.values())==1 and min(weights.values())>=0
    labels=range(1,16)
    M=[[F(sum(tuple(sorted([a,b,i,j])) in valid for a in S for b in S),len(S)**2) for j in labels] for i in labels]
    z=[sum(row[j-1]*w for j,w in weights.items()) for row in M]
    assert max(z)<=v and sum(z[i-1]*w for i,w in weights.items())==v
    check([[z[i]*z[j]-v*M[i][j] for j in range(15)] for i in range(15)])
    hist[v]+=1
print(len(valid),sum(hist.values()),max(hist),hist[max(hist)])
assert sum(hist.values())==44 and max(hist)==F(16,33)
