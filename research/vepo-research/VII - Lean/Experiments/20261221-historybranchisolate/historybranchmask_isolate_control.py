"""Classify all bounded global pair collisions."""
from historybranchmask_gate_control import survivors,table,model
from historybranchmask_cover_control import required


def verify(n,order,gs):
    pairs,rows=table(n,order,gs)
    isolated=total=0
    for p in pairs:
        a,b=p
        out=survivors(p,pairs,rows)
        assert p in out
        if required(a,b) and a:
            assert out=={p}
            isolated+=1
        elif required(a,b):
            assert out=={(s,t) for s,t in pairs if s^t==b}
        else:
            assert len(out)>1
        total+=1
    return isolated,total


def run(where,build=False):
    for n in range(1,5):
        a,b=verify(n,list(range(n+4)),[model(n,s) for s in range(2**n)])
        print(n,"leaves,",a,"nonbottom isolations among",b,"pairs")
