"""Compare the combined proxy with true membership and force its failure."""
from forkone_controls import execute
from forkpool_fan_control import parse,score
from forkpool_pair_control import member


def run(where,build=False):
    ids=[2,3,4]
    g=[(x,1) for x in ids]
    worlds=[g,g[:-1],g+[(2,0),(3,0)],g+[(x,0) for x in ids],g+[(2,3)]]
    src=f"""#eval do
  let p := ForkOne.emit {ids} {ids} 5 1
  IO.println p.rows
  IO.println p.inputs
  for g in {worlds} do
    IO.println (KeepTrial.observe g p)
    IO.println (ForkOne.play {ids} g 1 2 5 false)
"""
    lines=execute(where,src)
    rows,tips=map(parse,lines[:2])
    for j,es in enumerate(worlds):
        s=score(es,rows,tips)
        trial,chosen=map(parse,lines[2+2*j:4+2*j])
        assert s[5]==12
        assert trial==(min(s,key=lambda x:(s[x],x))==1)==(j in (0,2))
        assert chosen==member(ids,es,1)==(j==0)
        print(es,s,trial,chosen)
    print("Forced single packet misses a shared rival, scheduled pair rejects it")
