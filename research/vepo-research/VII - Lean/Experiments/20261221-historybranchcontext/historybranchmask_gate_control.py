"""Removing context-sensitive probes permits unintended collisions."""
from historybranchmask_anchor_control import table,model


def survivors(p,pairs,rows):
    out=set(pairs)
    for w,eq,raw in rows:
        if p in eq:
            out&=raw
    return out


def run(where,build=False):
    n=3
    pairs,rows=table(n,list(range(7)),[model(n,s) for s in range(8)])
    short=[row for row in rows if len(row[0])-row[0].count(6)<=2]
    assert (5,6) in survivors((1,2),pairs,short)
    assert survivors((1,2),pairs,rows)=={(1,2)}
    print("a swap in the wrong context survives pair-only words")
