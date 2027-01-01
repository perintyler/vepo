"""Diagnostic certificate oracle for finite acyclic unit rows.

Rows are keyed by lexically ordered IDs. None denotes an unread whole row.
Return a target for a changed answer, or None for a universal certificate.
No check of the discovery sequence is intended.
"""
from math import inf


def witness(rows, word):
    ids = tuple(rows)
    word = tuple(word)
    if None in rows or not set(word).issubset(rows):
        raise ValueError("reserved ID or unnamed input")
    pending = {p for p in rows if rows[p] is None}
    distance = {}
    users = {x:set() for x in rows}
    wait = {x:set(r or ()) for x,r in rows.items()}
    for x,parents in wait.items():
        for y in parents:
            if y not in rows:
                raise ValueError("missing parent")
            users[y].add(x)
    ready = [x for x in rows if not wait[x]]
    while ready:
        x = ready.pop()
        row = distance[x] = {x:0}
        for y in rows[x] or ():
            for z,d in distance[y].items():
                row[z] = min(row.get(z,inf),d+1)
        for u in users[x]:
            wait[u].remove(x)
            if not wait[u]:
                ready.append(u)
    if len(distance)!=len(rows):
        raise ValueError("cycle")
    def dist(i,j):
        return distance[i].get(j,inf)
    tips = tuple(dict.fromkeys(word))
    top = tuple(i for i in tips if all(i==j or dist(j,i)==inf for j in tips))
    def cost(w,x):
        return sum(dist(i,x) for i in w)
    tests = []
    for w in (word,top):
        if len(w)<2:
            continue
        score,d = min((cost(w,x),x) for x in ids)
        tests.append((w,None if score==inf else d))
    for x in ids:
        eligible = pending.difference(distance[x])
        if not eligible:
            continue
        lower = {i:min(dist(i,x), min(dist(i,p)+1 for p in eligible)) for i in tips}
        if x in top and any(i!=x and lower[i]<inf for i in tips):
            return x
        for w,d in tests:
            if d==x:
                continue
            score = sum(lower[i] for i in w)
            if score==inf:
                continue
            if d is None:
                return x
            incumbent = sum(min(dist(i,d),lower[i]+dist(x,d)) for i in w)
            if (score,x)<(incumbent,d):
                return x
    return None
