"""Check scores, including a repeated-tip control and a score-only change."""
from historytips_origin_control import get
from historydag_cut_control import answer,distances


def run(where,build=False):
    for t,w in [([[0,0,1]],[0,0,0,1]),([[0,0,0,1]],[9,2,1,4])]:
        row,v=get(where,2,t,[w])
        ids,g,h,rows,_,u,q,r,full,center=row
        more=[(i,j) for i,ps in rows for j in ps]
        for graph in [g,h]:
            score,winner=answer(graph,v)
            assert answer(graph+more,r)==(score+len(r),winner)
            left=[distances(graph,i) for i in v]
            right=[distances(graph+more,i) for i in r]
            common=lambda ds: set.intersection(*map(set,ds))
            assert common(left)==common(right)
            for i in common(left):
                assert sum(d[i] for d in right)==sum(d[i] for d in left)+len(r)
        print("projected",v,"offset",len(r),"branch raw",full)
    g=[(0,2),(1,2)]
    h=[(0,3),(3,2),(1,2)]
    tips=[(10,0),(11,1)]
    assert answer(g,[0,0])==(0,0) and answer(g+tips,[10,10])==(0,10)
    assert [answer(graph+tips,[10,11]) for graph in [g,h]]==[(4,2),(5,2)]
    print("repeated tip wins, score-only change preserves ID")
