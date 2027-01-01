"""Check when there is any allowed strategy at all."""
from historyviewmaximal_top_control import channels,allowed,ident,scripts,maximal,product


def run(where,build=False):
    empty=0
    for keys in channels():
        p=maximal(keys)
        rows=scripts(keys)
        for m,b in product(range(16),[False,True]):
            some=bool(allowed(rows,m,b))
            assert some==bool(allowed([p],m,b))
            empty+=not some
    assert empty>0
    print(empty,"vacuous cases among 8192")
