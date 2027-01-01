"""Check an adaptive continuation applied outside a chosen joint response class."""
from historyviewfiber_two_control import execute,literal_eval,model,view,ranks


def run(where,build=False):
    code="""#eval do
  for x in cube 2 do
    for ws in ([[],[[2,5]],[[3,5]],[[2,3,5]]] : List (List (List Nat))) do
      let t := refineTree bothBits ws x (HistoryAdaptiveSample.fixed [[2,5],[3,5]])
      IO.println ((cube 2).map (route bothBits t))
"""
    rows=list(map(literal_eval,execute(where,code)))
    assert len(rows)==16
    for k,paths in enumerate(rows):
        x,j=divmod(k,4)
        ws=[[],[[2,5]],[[3,5]],[[2,3,5]]][j]
        expected=[[view(model(2,i),w) for w in ws] for i in range(4)]
        for i,path in enumerate(paths):
            assert path==(ws if expected[i]==expected[x] else ws+[[2,5],[3,5]])
        replies=[[view(model(2,i),w) for w in path] for i,path in enumerate(paths)]
        assert ranks(replies)==ranks([None if a==expected[x] else i for i,a in enumerate(expected)])
    print("16 class refinements, 64 realized routes")
