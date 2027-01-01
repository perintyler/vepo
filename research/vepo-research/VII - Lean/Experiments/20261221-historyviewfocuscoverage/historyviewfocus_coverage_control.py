"""Check identity coverage after restricting to at most one nonsingleton class."""
from historyviewfocus_narrow_control import check,queries,ident,adequate,subsets,product


def valid(keys,limited,m):
    return [p for p in keys if not limited or all(p.count(p[x])==1 for x in ident if m>>x&1)]


def run(where,build=False):
    for keys in [[ident],[ident,(0,0,0,1)],queries(True)]:
        menus,focused=check(keys)
        for limited,m in product([False,True],range(16)):
            for xs in subsets(4):
                for rev in [False,True]:
                    def test(rows):
                        return all(adequate(xs,ident,p,m) if rev else adequate(xs,p,ident,m)
                                   for p in valid(rows,limited,m))
                    assert test(menus)==test(focused)
    print("3072 identity coverage checks")
