from shifts import *
from trace_index import value

def collect(t):
    d=t.d
    ids=sorted(set(i for i,k in t.ob))
    rev=[[] for _ in t.g]
    for u,row in enumerate(t.g):
        d.charge(len(row))
        for v,j in row:rev[v].append((u,j))
    table={i:[] for i in ids}
    for j in range(t.d.n):
        a=d.solve(rev,[1 if m&(1<<j) else 0 for m in t.m])
        for i in ids:table[i].append(a[i])
    return table

if __name__=='__main__':
    t=Groups('513')
    H,C=setup(t)
    table=collect(t)
    W=union(t.d.supports[v] for row in table.values() for v in row)
    print(t.d.visits,len(t.d.nodes),len(t.d.ops),labels(W),labels(C))
    P=((1<<t.d.n)-1)^H
    for b in bits(P):
        print(labels(b),labels(union(t.d.supports[row[b.bit_length()-1]] for row in table.values())))
    print('classes',len(set(tuple(v) for v in table.values())))
    print('supports',sorted(set(labels(union(t.d.supports[v] for v in row)) for row in table.values())))
