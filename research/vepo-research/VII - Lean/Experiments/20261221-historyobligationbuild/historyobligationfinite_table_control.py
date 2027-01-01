"""Check least sets in cycles with and without a seed."""
from historyobligationfinite_exhaust_control import evaluate


def run(where,build=False):
    ring=[(i,None,False,(i+1)%4) for i in range(4)]
    seed=(3,1,True,4)
    cases=[(5,g,[],(1,0,(0,0))) for g in
           [ring,ring+[seed],ring+ring+[seed,seed],[(0,1,False,1)]+ring[1:]+[seed]]]
    rows=list(evaluate(where,cases))
    assert rows[0]==(True,(set(),)*5)
    assert rows[1]==rows[2]==(True,({1},)*4+(set(),))
    assert rows[3]==(True,(set(),{1},{1},{1},set()))
    print(len(rows),"cycle and duplicate-edge examples")
