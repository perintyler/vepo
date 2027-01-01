"""Confirm precisely one equality is lost in each sparse menu change."""
from historyviewmenus_catalog_control import ranks
from historyviewredpairs_free_control import model,view,literal_eval,execute,adequate


def run(where,build=False):
    code="""#eval do
  for x in cube 3 do
    for i in List.finRange 3 do
      IO.println [HistoryBranchHierarchy.words (HistoryBranchSupport.sparse x i),
        HistoryBranchHierarchy.words (splitMenu x i)]
"""
    pairs=list(map(literal_eval,execute(where,code)))
    assert len(pairs)==24
    for k,pair in enumerate(pairs):
        x,i=divmod(k,3)
        y=x^(1<<i)
        f,g=[ranks([[view(model(3,j),w)[2] for w in ws] for j in range(8)]) for ws in pair]
        cuts=[(u,v) for u in range(8) for v in range(u) if (f[u]==f[v])!=(g[u]==g[v])]
        assert cuts==[(max(x,y),min(x,y))] and f[x]==f[y]
        if x==4 and i==0:
            assert f.count(f[3])==g.count(g[3])==1
            assert not adequate([3,5,6,7],f,g,8)
            assert adequate([3,4,5,6,7],f,g,8)
    print("24 sparse menu changes and a missed split when input 4 is absent")
