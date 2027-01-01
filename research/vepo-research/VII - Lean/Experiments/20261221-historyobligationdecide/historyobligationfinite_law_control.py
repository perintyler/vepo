"""Exercise each rejection reason and compare the emitted least policy."""
from historyobligationfinite_exhaust_control import evaluate,models


def run(where,build=False):
    g=[(0,0,False,1),(1,1,False,2),(2,0,True,3),(2,1,True,3)]
    cap=(2,3,(1,2))
    cases=[(4,g,[0],cap),(4,g,[1],cap),(4,g,[0],(1,3,(1,2))),
           (4,g,[0],(2,2,(1,2))),(4,g+[(3,None,True,3)],[0],cap)]
    out=list(evaluate(where,cases))
    assert [bit for bit,row in out]==[True,False,False,False,False]
    for case,(bit,row) in zip(cases,out,strict=True):
        valid=list(models(*case))
        assert bool(valid)==bit and (not bit or row in valid)
    print("valid policy, cold, slot, weight and error cases")
