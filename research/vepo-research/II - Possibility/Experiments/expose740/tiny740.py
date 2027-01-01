from centers740 import *
from random import Random
def tiny():
    rng=Random(718)
    V=range(1,5)
    grid=[dict(zip(V,s)) for s in product([False,True],repeat=4)]
    def t():return rng.choice([*V,*(-i for i in V),TRUE,-TRUE])
    tally=Counter()
    for _ in range(399):
        x=rng.choice(grid)
        B={r for r in [(t(),t()) for i in V] if valid(x,[r])}
        F=B|{(t(),t()) for i in range(rng.randrange(5))}
        K=[(rng.randrange(3),(t(),t()),rng.randrange(1,4)) for j in range(8)]
        D={0:K[0][1]}
        out=run((x,B,F,D,K),grid)
        tally['cases']+=1
        if out:
            tally.update(unique=1,coverage=out[0],duplicate=out[1])
    # Two flips can yield one changed label by different old states
    args=({1:False,2:False},set(),set(),{},[(0,(1,2),1)])
    out=run(args,[{1:a,2:b} for a,b in product([False,True],repeat=2)])
    assert out[:2]==(1,1)
    print("tiny",dict(tally),out[:3])
if __name__=='__main__':tiny()
