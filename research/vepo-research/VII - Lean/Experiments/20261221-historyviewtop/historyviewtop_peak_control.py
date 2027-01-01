"""Compare partitions of reduced graph replies with the top-neighbor test."""
from historyviewtop_controls import execute
from historyviewmenus_catalog_control import ranks,model,view,subsets,literal_eval,product,adequate


def profiles(n,order=None,graphs=None):
    if order is None:
        order=list(range(n+4))
        graphs=[model(n,i) for i in range(2**n)]
    keys=[]
    for group in subsets(n):
        word=[order[i+2] for i in group]+[order[n+3]]
        keys.append(ranks([view(g,word)[2] for g in graphs]))
    menus={(0,)*(2**n)}
    for k in keys:
        menus|={ranks(list(zip(p,k))) for p in menus}
    top=2**n-1
    for p in menus:
        assert (len(set(p))==2**n)==all(p[top]!=p[top^(1<<i)] for i in range(n))
    return menus


def tableTop(where,n,rev,limited,ms):
    code=f"""#eval do
  for m in ({ms} : List Nat) do
    IO.println (packedTop {n} {str(rev).lower()} {str(limited).lower()} m)
"""
    rows=list(map(literal_eval,execute(where,code)))
    assert len(rows)==len(ms)
    return rows


def run(where,build=False):
    for n in range(1,4):
        print(n,len(profiles(n)),"distinct reduced partitions")
    ms=[128,1]
    assert tableTop(where,3,False,False,ms)==[[3,5,6,7],[0,3,5,6,7]]
    assert tableTop(where,3,False,True,ms)==[[7],[0,3,5,6,7]]
