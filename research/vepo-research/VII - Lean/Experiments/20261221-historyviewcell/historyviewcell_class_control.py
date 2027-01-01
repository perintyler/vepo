"""Check the two-member class rule on adaptive families with an injective fallback."""
from historyviewtriple_select_control import scripts,queries,subsets,literal_eval,adequate,product
from historyviewfiber_two_control import classes,pairs

ident=tuple(range(4))


def check(keys):
    menus=scripts(keys)
    cells=[set(c) for c in classes(keys) if len(c)>1]
    edges=pairs(keys)
    deficient=0
    for limited,rev,m in product([False,True],[False,True],range(16)):
        hits={x for x in ident if m>>x&1}
        protected=hits if limited else set()
        needs=len(hits)>int(rev)
        possible=[p for p in menus if all(p.count(p[x])==1 for x in protected)]
        assert ident in possible
        valid=[]
        for xs in subsets(4):
            passed=all(adequate(xs,ident,p,m) if rev else adequate(xs,p,ident,m) for p in possible)
            expected=hits<=set(xs) and (not needs or all(
                len(c.intersection(xs))>=2 for c in cells if not c.intersection(protected)))
            assert passed==expected,(keys,xs,m,limited,rev)
            if passed:
                valid.append(set(xs))
        core=set.intersection(*valid)
        must=hits|{x for pair in edges if needs and not protected.intersection(pair) for x in pair}
        assert core==must
        assert (core in valid)==any(all(x<=y for y in valid) for x in valid)
        deficient+=int(core not in valid)
    print(len(menus),"adaptive partitions, 1024 decisions, no least in",deficient,"of 64 settings")
    return deficient


def run(where,build=False):
    assert check([ident])>0
