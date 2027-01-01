"""A single hidden deletion removes reach unless the detour is present."""
from ast import literal_eval
from itertools import product
from historyboth_entry_control import view
from historycut_controls import execute
from walk_local_control import distances


def chains(where):
    lines=execute(where,"""#eval do
  for d in [false,true] do
    for on in [true,false] do
      IO.println (emit d on)""")
    assert len(lines)==4
    for j in range(2):
        hi,lo=map(literal_eval,lines[2*j:2*j+2])
        assert hi==lo+[(2,3)]
        assert lo==[(0,2),(3,1)]+([(2,4),(4,3)] if j else [])
        assert distances(hi,0)[1]==3
        assert distances(lo,0).get(1)==(4 if j else None)
        yield hi,lo


def run(where,build=False):
    (hi,lo),(x,y)=chains(where)
    count=0
    for n in range(1,7):
        for w in product([0,1],repeat=n):
            a,b=view(hi,w),view(lo,w)
            assert (a!=b)==(len(set(w))==2)
            assert (a[0]!=b[0])==(a!=b)
            assert view(x,w)==view(y,w)
            count+=1
    for i in range(2,6):
        padded=[0,1]+list(range(10,10+i))
        assert view(hi,padded)[0]!=view(lo,padded)[0]
    print(count,"old words on both deletion pairs and four oversized padded queries")
