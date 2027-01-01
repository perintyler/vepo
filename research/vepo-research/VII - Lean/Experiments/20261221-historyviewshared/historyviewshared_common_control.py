"""Check policy lists on every split of a finite family at several depths."""
from ast import literal_eval
from historyviewinterval_depth_control import family
from historyviewshared_controls import execute


def valid(t,lists):
    assert len(lists)==len(t)+1
    return not lists[0] and all(len(b)<=1 and (not hit or (x is not None and x in a))
        and all(k==x or k in a for k in b)
        for (x,hit),a,b in zip(t,lists,lists[1:]))


def simulate(where,a,b):
    code=family(a,b)+"""#eval do
  for k in [:3] do
    for us in [[],moreT k] do
      let ts := baseT k
      let w := turn k goalA
      let p := joint ts us id w SingletonTrace.enough
      for d in [:6] do
        let g := select ts id w (fun _ _ => d)
        for t in ts++us do
          IO.println ((List.range (t.length+1)).map fun j => p (g (t.take j) (t.drop j)))
"""
    rows=iter(map(literal_eval,execute(where,code)))
    checks=0
    for k in range(3):
        pre=[(a,False),(b,False)]+[(None,False)]*k
        ts=[pre+[(x,True)] for x in (a,b)]
        for us in [[],[ts[0]+[(b,False)]]]:
            for d in range(6):
                works=[valid(t,next(rows)) for t in ts+us]
                assert all(works)==((a==b or d>k) and (not us or d<=1))
                checks+=1
    assert next(rows,None) is None
    return checks


def run(where,build=False):
    print(simulate(where,0,1)+simulate(where,0,0),"uniform policy comparisons")
