from tree220 import *
rng=Random(220)
for trial in range(96):
    n=rng.randrange(1,8)
    D=rng.getrandbits(n)
    H={rng.getrandbits(n) for _ in range(rng.randrange(5))}
    prices={rng.getrandbits(n):rng.randrange(-7,8) for _ in range(10)}
    w=Work()
    r=adversary(D,H,prices,w)
    good=[m for m in range(1<<n)if not m&~D and all(m&h for h in H) and sum(c for p,c in prices.items() if m&p)>0]
    assert r in good if good else r is None
print("adversary",96)
for t,n,g,R,C in fixtures():
    if t!='513':continue
    w=Work()
    X=Trial(n,g,R,w)
    J=620757025
    m=sum(1<<i for i in [177,227,266,334,411,415,464])
    key=X.code(m)&J
    r=X.winners(X.code(m))
    print("counter",key,r,[value(R,x,m)for x in X.B])
    for y in X.S.values():
        if X.code(y)&J==key and not r&X.winners(X.code(y)):
            print("versus",y.bit_length()-1,[value(R,x,y)for x in X.B])
            break
    print("unselected",[i for i in range(len(X.labels))if not 137428553505>>i&1])
