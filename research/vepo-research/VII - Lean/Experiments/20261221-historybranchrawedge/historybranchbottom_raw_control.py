"""Compute actual raw and joint signatures on the exceptional menus."""
from historybranchbottom_edge_control import edge,joint,combinations,model


def check(n,order,graphs):
    for i in range(n):
        ws=[[order[x] for x in w] for w in edge(n,i)]
        rows=[tuple(joint(h,w) for w in ws) for h in graphs]
        raw=[tuple(v[1] for v in row) for row in rows]
        assert len(set(raw))==2**n-1 and raw[0]==raw[1<<i]
        assert len(set(rows))==(2**n if n>1 else 1)


def run(where,build=False):
    for n in range(1,8):
        check(n,list(range(n+4)),[model(n,s) for s in range(2**n)])
    print("28 isolated raw pairs including width one")
