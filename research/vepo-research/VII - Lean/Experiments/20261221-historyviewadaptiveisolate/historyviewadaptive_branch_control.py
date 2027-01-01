"""Check all oriented one-bit edges under adaptive raw and joint reads."""
from historyviewadaptive_paths_control import execute,model,view,literal_eval


def run(where,build=False):
    for f in ["rawBit","bothBits"]:
        code=f"""#eval do
  for x in cube 3 do
    for i in List.finRange 3 do
      IO.println ((cube 3).map (route {f} (branch {f} x i)))
"""
        rows=list(map(literal_eval,execute(where,code)))
        assert len(rows)==24
        for k,routes in enumerate(rows):
            x,i=divmod(k,3)
            y=x^(1<<i)
            assert [len(v) for v in routes]==[2 if j in (x,y) else 3 for j in range(8)]
            replies=[[view(model(3,j),w) for w in ws] for j,ws in enumerate(routes)]
            if f=="rawBit":
                replies=[[a[1] for a in row] for row in replies]
            assert [(a,b) for a in range(8) for b in range(a) if replies[a]==replies[b]]==[
                (max(x,y),min(x,y))]
    print("48 oriented three-bit branch controls")
