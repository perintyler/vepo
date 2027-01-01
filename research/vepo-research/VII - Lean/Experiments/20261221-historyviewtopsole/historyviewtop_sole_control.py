"""Check the sparse witnesses for each top edge on three bits."""
from historyviewtop_peak_control import execute,literal_eval,model,view


def run(where,build=False):
    code="""#eval do
  for i in List.finRange 3 do
    IO.println (HistoryBranchHierarchy.words (HistoryBranchSupport.sparse (peak 3) i))
"""
    menus=list(map(literal_eval,execute(where,code)))
    assert len(menus)==3
    for i,ws in enumerate(menus):
        replies=[[view(model(3,x),w)[2] for w in ws] for x in range(8)]
        assert [(x,y) for x in range(8) for y in range(x) if replies[x]==replies[y]]==[(7,7^(1<<i))]
    print("Three isolated top edges")
