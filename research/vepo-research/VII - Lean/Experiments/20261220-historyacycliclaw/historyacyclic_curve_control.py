"""Enumerate graph comparisons satisfying the one-child premise."""
from itertools import combinations,permutations
from historyacyclic_image_control import dags
from historyacyclic_pair_control import loops
from historyacyclic_raw_control import deletion
from historyboth_entry_control import view
from historydag_cut_control import distances


def signature(h,d):
    ans=[]
    for e in [None,[],[(14,0)],[(14,1)]][:1+3*d]:
        for x,y in permutations([0,1] if e is None else [0,1,14],2):
            ans.append(view(h+(e or []),[x,x,y]))
    return ans


def run(where,build=False):
    cases=list(dags())+list(loops())+list(deletion())
    sig=[(signature(h,0),signature(h,1),view(h,[0,1]),
          0 in distances(h,1) and 1 in distances(h,0)) for h in cases]
    passing=hidden=exposed=0
    for (s,t,v,a),(u,w,z,b) in combinations(sig,2):
        if s==u and v!=z:
            if t==w:
                assert a and b
                hidden+=1
            else:
                exposed+=1
        passing+=int(t==w and v==z)
    assert min(passing,hidden,exposed)>0
    print(passing,"agreements,",hidden,"mutual exceptions,",exposed,"detected by one child")
