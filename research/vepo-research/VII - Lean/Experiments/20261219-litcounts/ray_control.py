"""Check guarded excess costs on sparse tables and a two-row clipping trap."""
from itertools import product
from literal_control import close,fares,menu,build,graph

def run():
    cases=0
    for a,b in product([None,0,1,2],repeat=2):
        t={i:({1:v} if v is not None else {}) for i,v in zip([2,3],[a,b])}
        for i,j in product([2,3],repeat=2):
            for d in range(13):
                for c in (1,2,3,4):
                    actual=fares(t,((i,1),(j,d+1))).get(c)
                    base=fares(t,((i,1),(j,min(d,2)+1))).get(c)
                    if base is not None and c not in close(t,i):
                        base+=max(0,d-2)
                    assert base==actual
                    cases+=1
    print("route costs",cases)
    tables=[{2:{0:0,1:p},3:{2:0,1:2}} for p in (1,2)]
    alphabet=[2,3]+[((i,1),(j,1+d)) for i,j,d in product([2,3],[2,3],range(3))]
    for k in range(2,5):
        for w in product(alphabet,repeat=k):
            x,y=[menu(t,w) for t in tables]
            assert x[1]==y[1]
            cases+=1
    w=[2,((3,1),(2,5))]
    ps,ids=build(w)
    assert [graph(t,ps,ids) for t in tables]==[(4,1),(5,0)]
    print("including bounded words",cases,"excess 2 switches winner")
    assert cases<1000000

if __name__=="__main__":
    run()
