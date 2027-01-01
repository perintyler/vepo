"""Compare shortest-path pruning to recomputation on all small extensions."""
from itertools import combinations, combinations_with_replacement, product


def powerset(xs):
    return [x for n in range(len(xs)+1) for x in combinations(xs,n)]


def distances(graph):
    rows = {}
    for x, parents in graph.items():
        row = {x: 0}
        for y in parents:
            for z, n in rows[y].items():
                row[z] = min(row.get(z, n+1), n+1)
        rows[x] = row
    return rows


def win(rows, word):
    common = set.intersection(*(set(rows[x]) for x in word))
    return min(((sum(rows[x][z] for x in word),z) for z in common), default=None)


def paint(result):
    return result and result[1] != 1


def prune(ext, jobs):
    thin = {x: set() for x in ext}
    for rows, result in jobs:
        if result is None:
            continue
        _, z = result
        for x, parents in ext.items():
            if x != z and z in rows[x]:
                thin[x].add(min(y for y in parents if rows[y].get(z)==rows[x][z]-1))
    return thin


def star(root):
    return {root: (),1: (root,),3: (root,)}


def trials():
    total = changed = missing = unary = differs = 0
    tips = (1,3,4,5,6)
    for ps in product(*(powerset(tips[:i]) for i in range(2,5))):
        ext = dict(zip(tips[2:],ps))
        rows = [distances(star(r) | ext) for r in (0,2)]
        for w in combinations_with_replacement(tips,2):
            total += 1
            results = [win(t,w) for t in rows]
            thin = prune(ext, zip(rows,results))
            assert max(map(len,thin.values())) <= 2
            assert [win(distances(star(r) | thin),w) for r in (0,2)] == results
            changed += any(len(thin[x])<len(ext[x]) for x in ext)
            missing += None in results
            if max(map(len,ext.values())) <= 1:
                unary += 1
                assert paint(results[0])==paint(results[1])
            differs += paint(results[0])!=paint(results[1])
    print(total, "pruned exactly,", changed, "changed,", missing, "missing,", unary,
          "unary,", differs, "different colors")
    assert differs and changed and missing and unary


if __name__ == "__main__":
    trials()
    fork = {4:(1,),5:(4,),6:(3,5)}
    for r in (0,2):
        rows = distances(star(r)|fork)
        assert win(rows,(1,6)) == (3,min(1,r))
    # Independent two-root construction. Each side has two visible children.
    for a,b in [(1,2),(2,1)]:
        old = {a:(),b:(),3:(a,),4:(a,),5:(b,),6:(b,)}
        r = distances(old | {7:(3,5),8:(4,6)})
        assert win(r,(7,8)) == (4,1)
        print("root of first branch",a,"winner from first branch",a==1)
