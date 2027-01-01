"""A change invisible to every nonzero input can split zero from the rest."""
from historyviewpairs_sample_control import model,view,literal_eval,execute,adequate


def run(where,build=False):
    ws=list(map(literal_eval,execute(where,"#eval zeroWord 2\n#eval zeroWord 3")))
    for n,w in zip([2,3],ws,strict=True):
        target=[view(model(n,i),w) for i in range(2**n)]
        source=[0]*len(target)
        assert target[0]!=target[1] and all(x==target[1] for x in target[1:])
        assert not adequate(range(1,2**n),source,target,2)
        assert adequate(range(2**n),source,target,2)
    print("Zero is indispensable for the joint change at widths two and three")
