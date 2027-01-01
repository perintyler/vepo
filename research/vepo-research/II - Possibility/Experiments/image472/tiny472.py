from image472 import *
r=Random(472)
L=Work()
for _ in range(100):
    def part():return {i for i in range(20) if r.randrange(8)==0}
    D=[(part(),part()) for _ in range(8)]
    f,C=discover(D,set(),L)
    outputs=[frozenset(assemble(D,set(),x)) for x in range(256)]
    for req in [set(),set(C)&part()]:
        h=Counter(Counter(o for o in outputs if req<=o).values())
        for flag in [False,True]:assert h==image(8,C,req,flag,L)
print(25600,dict(L))
