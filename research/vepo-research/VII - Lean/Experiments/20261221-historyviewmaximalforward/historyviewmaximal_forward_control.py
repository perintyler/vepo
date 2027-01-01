"""Compare maximal and all allowed strategy checks when separation fails."""
from historyviewmaximal_top_control import channels,allowed,ident,scripts,maximal,product,adequate


def check(rev):
    matched,failed=0,0
    for keys in channels():
        p=maximal(keys)
        rows=scripts(keys)
        for m,b in product(range(16),[False,True]):
            a,g=allowed(rows,m,b),allowed([p],m,b)
            for l in range(16):
                xs=[i for i in ident if l>>i&1]
                valid=lambda r: all(adequate(xs,ident,k,m) if rev else adequate(xs,k,ident,m) for k in r)
                if p!=ident:
                    assert valid(a)==valid(g)
                    matched+=1
                elif valid(a)!=valid(g):
                    failed+=1
    assert failed>0
    print("Reverse" if rev else "Forward",matched,"nonseparating checks,",failed,"separating failures")


def run(where,build=False):
    check(False)
