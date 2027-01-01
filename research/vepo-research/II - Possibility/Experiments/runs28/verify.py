from trials import *
import scans,random
def tiny():
    rng=random.Random(66)
    for n in range(3,81,3):
        rules=[(-i,j) for i in range(1,n+1) for j in range(1,n+1) if i!=j and rng.random()<0.04]
        assert floors._reach(n,rules,Budget())==scans._reach(n,rules,Budget())
    for f in [[],[(-i,i+1) for i in range(1,80)],[(-i,i%80+1) for i in range(1,81)]]:
        assert floors._reach(80,f,Budget())==scans._reach(80,f,Budget())
    print('tiny closures',29)

def compare_graph(name,r,g,off=0):
    before,after=scans.Budget(),Budget()
    a=scans.frontier(g,r,off=off,budget=before)
    b=floors.frontier(g,r,off=off,budget=after)
    assert a==b and before.candidates==after.candidates and before.states==after.states
    print(name,len(g),before.steps,after.steps,after.scans,after.candidates)

tiny()
for tag,r,g in frames():
    compare_graph(tag,r,g)
    if tag=='relative': compare_graph(tag+'-frozen',r,g,16528350247886459560174)
for tag,r,g,_ in fresh(): compare_graph(tag,r,g)
