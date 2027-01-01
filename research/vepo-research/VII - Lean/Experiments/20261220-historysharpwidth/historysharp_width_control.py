"""Direct witnesses with one duplicate, full unary schedule and a shorter control."""
from ast import literal_eval
from historysharp_controls import execute
from historysharp_ratio_control import graphs
from historyboth_entry_control import view


def probe(w,a,b):
    h,g=graphs(a,b)
    fresh=10000
    labels=list(dict.fromkeys(w))
    child={x:fresh+i for i,x in enumerate(labels)}
    rows=[(child[x],int(i>=a)) for i,x in enumerate(labels)]
    q=list(map(child.get,w))
    y,z=view(h+rows,q),view(g+rows,q)
    assert y[0]==z[0] and y[1]==z[1] and y[2]==2 and z[2]==3
    # Use an old label for the first class. It disappears in the maximal query.
    old=[0 if i==fresh else i for i in q]
    assert view(h+rows[1:],old)==view(g+rows[1:],old)
    return y,z


def run(where,build=False):
    src="""#eval do
  for n in List.range 25 do
    let w := if n%2=1 then split n else blocks n (part n)
    IO.println (exampleWord n)
    IO.println (w.count 0)"""
    it=iter(execute(where,src))
    cases=0
    for n in range(25):
        w,a=literal_eval(next(it)),int(next(it))
        if n>=5 and n!=6:
            assert len(set(w))==n and len(w)==n+1
            probe(w,a,n-a)
            cases+=1
    assert not list(it)
    print(cases,"full-width maximal changes with a shorter equal control")
