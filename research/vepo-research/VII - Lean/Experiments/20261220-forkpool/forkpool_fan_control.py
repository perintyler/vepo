"""Compare the all-but-one test against every directed pair fault."""
from ast import literal_eval
from itertools import permutations, combinations
from forkgate_sparse_control import score
from forkpool_controls import execute


def parse(line):
    return literal_eval(line.replace("true","True").replace("false","False"))


def run(where,build=False):
    ids=[2,3,4,5]
    g=[(x,1) for x in ids]
    cases=[g]+[g+[(x,0),(y,0)] for x,y in combinations(ids,2)]+[
        g+[(x,6),(6,y)] for x,y in permutations(ids,2)]
    src=f"""#eval do
  let p := second {ids} 7 1 4
  IO.println p.rows
  IO.println p.inputs
  for es in {cases} do
    IO.println (KeepTrial.observe es p)
"""
    lines=execute(where,src)
    rows,tips=map(parse,lines[:2])
    assert [ps for _,ps in rows]==[[x for x in ids if x!=y] for y in ids]
    for k,(es,line) in enumerate(zip(cases,lines[2:],strict=True)):
        values=score(es,rows,tips)
        assert parse(line)==(min(values,key=lambda x:(values[x],x))==1)==(k==0)
        if 0<k<=6:
            assert values[0]==values[1]==8
        elif k>6:
            assert values[es[-1][1]]==6
    print(rows,tips,lines[2:])
    print("One packet detects every one of 6 shared rivals and 12 directed crossings")
