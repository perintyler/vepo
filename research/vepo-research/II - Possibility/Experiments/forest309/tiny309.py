from forest309 import *
rng=Random(309)
w=Work()
n=0
for case in range(100):
    def draw():return rng.randrange(-4,5)
    def edges():return [[draw()for _ in range(rng.randrange(4))]for _ in range(rng.randrange(4))]
    g=draw();a,b=edges(),edges()
    if case%3==0:a.append([1,2]);b.append([1,2])
    C=list(emit(g,a,b,w))
    for m in range(16):
        def live(v):return not v or bool(m>>abs(v)-1&1)==(v>0)
        def holds(L):return all(any(map(live,r))for r in L)
        assert holds(C)==(not live(g)or not holds(a)or holds(b))
        n+=1
print("cases",n,w)
