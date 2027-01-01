"""Two patterns cooperate on restricted pairs. Neither alone covers both."""
from historydag_cut_control import emit
from historyatomic_probe_control import patterns,separates,matches


def run(where,build=False):
    left,right,both=patterns[1:4]
    cases=[(w,0) for w in [left,right,both]]
    data=[]
    for (w,_),(hi,lo,*_) in zip(cases,emit(where,cases),strict=True):
        data.append([separates(hi,lo,sorted(set(w)),u) for u in [left,right,both]])
    assert data==[[True,False,True],[False,True,True],[False,False,True]]
    assert not any(all(matches(u,t) for t in [left,right]) for u in [left,right])
    print("restricted pairs and universal counterexample",data)
