"""Cross-check all identifying reduced validations at width two."""
from historyviewtop_peak_control import profiles,product,subsets,adequate,tableTop


def compare(where,limited,menus):
    ident=tuple(range(4))
    for rev in [False,True]:
        choices=tableTop(where,2,rev,limited,list(range(16)))
        for m,row in enumerate(choices):
            keys=[p for p in menus if not limited or
                  all(p.count(p[x])==1 for x in ident if m>>x&1)]
            assert ident in keys and len(set(row))==len(row)
            for xs in subsets(4):
                good=all(adequate(xs,ident,p,m) if rev else adequate(xs,p,ident,m) for p in keys)
                assert good==(set(row)<=set(xs)),(limited,rev,m,row,xs)
    print("Limited",limited,len(menus),"partitions, 512 decisions")


def run(where,build=False):
    compare(where,True,profiles(2))
