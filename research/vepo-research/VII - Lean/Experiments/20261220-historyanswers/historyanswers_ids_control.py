"""Compare full reports with IDs projected away from cost."""
from historyanswers_controls import execute
from historycut_reach_control import chains
from forkdual_root_control import outcome
from forkexit_family_control import observe


def report(graph,word):
    top,raw,mx=observe(graph,word)
    return f"({top}, ({outcome(raw)}, {outcome(mx)}))"


def run(where,build=False):
    _,(hi,lo)=chains(where)
    src="""#eval do
  for w in [[],[0],[1,0],[0,0,1]] do
    let h := WalkLayers.observe (HistoryDeletion.emit true true) w
    let g := WalkLayers.observe (HistoryDeletion.emit true false) w
    IO.println h
    IO.println g
    IO.println (ids h == ids g)"""
    lines=iter(execute(where,src))
    for w in [[],[0],[1,0],[0,0,1]]:
        a,b=next(lines),next(lines)
        assert a==report(hi,w) and b==report(lo,w),(a,b,report(hi,w))
        assert (a==b)==(len(w)<2) and next(lines)=="true"
    assert not list(lines)
    print("empty, singleton, mixed and repeated, two score changes and zero ID changes")
