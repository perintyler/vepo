"""Compare the old selector with a direct scan of the enlarged language."""
from historyviewinterval_depth_control import family,literal_eval
from historyviewfirst_controls import execute


def compare(where,a,b):
    code=family(a,b)+"""#eval do
  for k in [:4] do
    let ts := baseT k
    let w := turn k goalA
    for us in [[],moreT k,[[goalB]],[w]] do
      let c := SingletonTrace.enough
      let ds := depths ts us id w c
      IO.println [chooseDepth ts id w c,(testAny ts us id w c).toNat,(ds.head?.getD 99)]
"""
    rows=list(map(literal_eval,execute(where,code)))
    expected=[]
    for k in range(4):
        d=0 if a==b else k+1
        for yes in [True,d<=1,False,True]:
            expected.append([d,int(yes),d if yes else 99])
    assert rows==expected
    return len(rows)


def run(where,build=False):
    print(compare(where,0,0)+compare(where,0,1),"earliest depths and direct scans")
