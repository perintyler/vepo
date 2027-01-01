"""An empty-to-singleton joint alias forces all parallel aliases."""
from historybranchbottom_edge_control import table,model


def run(where,build=False):
    count=0
    for n in range(1,5):
        pairs,rows=table(n,list(range(n+4)),[model(n,s) for s in range(2**n)])
        for i in range(n):
            parallel={p for p in pairs if p[0]^p[1]==1<<i}
            for _,eq,_ in rows:
                if (0,1<<i) in eq:
                    assert parallel<=eq
                    count+=1
    print(count,"joint parallel implications")
