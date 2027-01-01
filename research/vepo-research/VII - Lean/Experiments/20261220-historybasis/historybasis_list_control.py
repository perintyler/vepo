"""Exhaust a finite target family with equivalent generators and trivial words."""
from historyatomic_face_control import matches


items=[[],[1],[1,1],[0,1],[0,0,1],[0,0,0,1],[0,1,2],[1,2,1,2,0,0],[1,0,0,0]]
N=len(items)
edges=[[len(set(v))>=2 and len(set(u))>=2 and matches(u,v) for v in items] for u in items]


def indices(mask):
    return [j for j in range(N) if mask>>j&1]


def implies(q,p):
    return all(len(set(items[i]))<2 or any(edges[j][i] for j in indices(q)) for i in indices(p))


def minimal(q,p):
    return implies(q,p) and all(not implies(q^(1<<i),p) for i in indices(q))


def run(where,build=False):
    all_items=(1<<N)-1
    bases=[indices(q) for q in range(1<<N) if minimal(q,all_items)]
    assert {tuple(b) for b in bases}=={(min(x,y),max(x,y)) for x in [5,8] for y in [6,7]}
    assert minimal(0,7)
    print("equivalent minimal sublists",bases,"empty basis for trivial patterns")
