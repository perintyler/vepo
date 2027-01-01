"""Check scores, including a shared fresh ancestor control."""
from historyline_link_control import get
from historydag_cut_control import answer,distances


def run(where,build=False):
    for t,w in [([[0,0,1]],[0,0,0,1]),([[0,0,0,1]],[9,2,1,4])]:
        row,v=get(where,2,t,[w])
        ids,g,h,rows,_,u,q,r,full,center=row
        more=[(i,j) for i,ps in rows for j in ps]
        shift=len(r)+r.count(r[0])*len(set(q)-set(r))
        for graph in [g,h]:
            score,winner=answer(graph,v)
            assert answer(graph+more,r)==(score+shift,winner)
            left=[distances(graph,i) for i in v]
            right=[distances(graph+more,i) for i in r]
            common=lambda ds: set.intersection(*map(set,ds))
            assert common(left)==common(right)
            for i in common(left):
                assert sum(d[i] for d in right)==sum(d[i] for d in left)+shift
        print("projected",v,"offset",shift,"branch raw",full)
    g=[(0,2),(1,2)]
    tips=[(10,7),(11,7),(7,0)]
    assert answer(g+tips,[10,11])==(2,7) and answer(g,[0,0])==(0,0)
    disjoint=[(10,6),(6,7),(7,0),(11,0)]
    assert answer(g+disjoint,[10,10,11])==(7,0)
    print("sharing a fresh parent changes the winner, disjoint repeated offset seven")
