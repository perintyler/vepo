import random,math
from collections import Counter
from root import run,C
from bar import curve
E=[(0,1),(2,3),(0,4),(2,4),(0,5),(2,5)]
W=[4,4,4,4,2,3]
D=[4,4,0,0,0,0]
# Costs excluding invariant dead charges
seen={i:curve(E,W,D,i) for i in range(64)}
assert max(len(v[2]) for v in seen.values())==1
def mark(h,m):
    return 3|h<<2|m<<4
types={'H':[mark(3,j) for j in (1,2)],'U':[mark(j,3) for j in (1,2)],'Z':[mark(i,j) for i in (1,2) for j in (1,2)]}
for k,expected in [('H',[2]),('U',[1]),('Z',[])]:
    assert all(seen[a][2]==expected for a in types[k])
print('types',[(k,[(a,seen[a]) for a in group]) for k,group in types.items()])
def player(A,budget,shuffled,eta,mode):
    M=len(A)
    q=0;used=0;value=0
    scale=M*eta
    for g in shuffled:
        mask=A[g]
        if used>=budget or mode=='none':fee=scale*5
        elif mode=='post':fee=q
        elif mode=='first':fee=0
        else:fee=scale
        score,f=run(E,[w*scale for w in W],[d*scale for d in D],fee,mask)
        c,base,items=seen[mask]
        charge,rem=divmod(score-fee*f,scale)
        assert rem==0
        y=f-mask.bit_count()-c
        assert 0<=y<=1 and y==sum(t*scale>fee for t in items)
        assert base-charge==sum(items[:y])
        value+=base-charge
        used+=y
        assert used<=budget
        q=max(0,q+y*M-budget)
    return value
def trial(A,budget,rng):
    M=len(A)
    oracle=sum(sorted((v for a in A for v in seen[a][2]),reverse=True)[:budget])
    order=list(range(M))
    rng.shuffle(order)
    return [oracle-player(A,budget,order,math.isqrt(M),'post'),oracle-player(A,budget,order,1,'first'),oracle-player(A,budget,order,1,'high')]
rng=random.Random(20261219)
for M in [16,64,256,1024]:
    for style in ('rare','mix','dense','zero'):
        results=[]
        for _ in range(18):
            if style=='rare':
                X=[rng.random() for i in range(M)]
                A=[rng.choice(types['H' if v<0.5 else 'U' if v<0.5+1/math.sqrt(M) else 'Z']) for v in X]
            elif style=='mix':A=[rng.randrange(64) for i in range(M)]
            elif style=='dense':A=[types['U'][0]]*(M//2)+[types['H'][0]]*(M//2)
            elif style=='zero':A=[types['Z'][0]]*M
            results.append(trial(A,M//2,rng))
        print(M,style,[(sum(z),max(z)) for z in zip(*results)],C,flush=True)
print('all',C)

