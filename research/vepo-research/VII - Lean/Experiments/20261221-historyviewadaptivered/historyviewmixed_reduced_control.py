"""Check the reduced adaptive branch for every three-bit position and pattern."""
from historyviewmixed_controls import execute
from historyviewadaptive_paths_control import literal_eval,model,view


def run(where,build=False):
    rows=list(map(literal_eval,execute(where,"""#eval do
  for x in cube 3 do
    for i in List.finRange 3 do
      IO.println ((cube 3).map (route reducedBit (branch reducedBit x i)))
""")))
    assert len(rows)==24
    for k,routes in enumerate(rows):
        x,i=divmod(k,3)
        y=x^(1<<i)
        replies=[[view(model(3,j),w)[2] for w in ws] for j,ws in enumerate(routes)]
        assert [(a,b) for a in range(8) for b in range(a) if replies[a]==replies[b]]==[
            (max(x,y),min(x,y))]
    print("24 isolated adaptive reduced pairs")
