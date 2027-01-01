"""Exact two-axis lex search over the original integer box, with small oracles."""
from itertools import product
from collections import defaultdict


def key(i, col, w):
    if any(n and a is None for n, a in zip(w, col)):
        return None
    return sum(n*a for n,a in zip(w,col) if n), i


def answer(table, w):
    return min((z for i, col in table.items() if (z := key(i,col,w)) is not None), default=None)


def grid(D):
    return [(2,0),(0,2), *product(range(1,D+2),repeat=2)]


def observations(table, D):
    return {w: answer(table,w) for w in grid(D)}


def fits(i, col, obs):
    for w, pair in obs.items():
        z = key(i,col,w)
        if z is not None and (pair is None or z < pair):
            return False
        if pair is not None and pair[1]==i and z!=pair:
            return False
    return True


def normal(table, D):
    assert all(len(col)==2 and all(a is None or 0<=a<=D for a in col) for col in table.values())
    obs = observations(table,D)
    active = defaultdict(set)
    for w,pair in obs.items():
        if pair is not None:
            active[pair[1]].update(i for i,n in enumerate(w) if n)
    out = {}
    for i, axes in sorted(active.items()):
        cols = product(*(range(D+1) if j in axes else [None] for j in range(2)))
        out[i] = next(col for col in cols if fits(i,col,obs))
    assert observations(out,D)==obs
    return out

def check_box():
    groups = defaultdict(list)
    seen = {}
    cols = list(product([0,1,None],repeat=2))
    for k in (2,3):
        for values in product(cols,repeat=k):
            table = dict(enumerate(values))
            obs = observations(table,1)
            signature = tuple(obs.values())
            g = normal(table,1)
            assert normal(g,1)==g
            assert normal(table,2)==g
            assert seen.setdefault(signature,g)==g
            groups[signature].append(table)
    assert len(groups)==len({tuple(t.items()) for t in seen.values()})==135
    for sig,tables in groups.items():
        g = seen[sig]
        # Exhaustively minimize over full tables independently, including absences.
        minimal = min(sum(a is not None for col in t.values() for a in col) for t in tables)
        assert minimal == sum(a is not None for col in g.values() for a in col)
        def order(t):
            return tuple(tuple(a if a is not None else -1 for a in t.get(i,(None,None))) for i in range(3))
        assert order(g)==min(map(order,tables))
    print(sum(map(len,groups.values())),"tables,",len(groups),"classes, compact lex representatives agree")


def slide():
    tables = [{0:(i,6-i),1:(1,5),2:(5,1),3:(0,None),4:(None,0)} for i in range(2,5)]
    for t in tables:
        c = normal(t,5)
        assert c==tables[0] and normal(t,6)==c
        assert answer(t,(1,1))==(6,0)
    bad = tables[0] | {0:(2,3)}
    assert answer(bad,(1,1))==(5,0)
    print("sliding tie",c,"and mixed-cell control",answer(bad,(1,1)))


if __name__=="__main__":
    check_box()
    slide()

