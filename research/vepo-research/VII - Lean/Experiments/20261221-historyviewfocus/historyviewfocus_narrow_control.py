"""Compare one-class strategies and unrestricted adaptive histories."""
from historyviewtriple_select_control import scripts,queries,subsets,literal_eval,adequate,product
from historyviewfiber_two_control import classes,ranks,view,model
from historyviewfocus_controls import execute

ident=tuple(range(4))


def thin(p):
    return sum(p.count(k)>1 for k in set(p))<=1


def collapse(p,x):
    return ranks([None if a==p[x] else i for i,a in enumerate(p)])


def check(keys):
    allp=scripts(keys)
    assert ident in allp
    target={p for p in allp if thin(p)}
    expected={collapse(p,x) for p,x in product(allp,range(4))}|{ident}
    assert expected==target
    return allp,target


def run(where,build=False):
    code="""#eval do
  for x in cube 2 do
    let t := HistoryAdaptiveFiber.refineTree bothBits [[2,5]] x
      (HistoryAdaptiveSample.fixed [[2,5],[3,5]])
    IO.println ((cube 2).map (route bothBits t))
"""
    paths=list(map(literal_eval,execute(where,code)))
    assert len(paths)==4
    for i,lists in enumerate(paths):
        row=ranks([[view(model(2,x),w) for w in ws] for x,ws in enumerate(lists)])
        assert thin(row) and row==collapse((0,1,0,1),i)
    print("Four focused scripts each retain one chosen class")
