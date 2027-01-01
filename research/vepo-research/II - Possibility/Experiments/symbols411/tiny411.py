from length411 import *
from itertools import product

def brute(d,c,cols):
    if not d or not cols:
        return 0
    return sum(c.values())+min(sum(brute([s for s in d if s[i]==a],{s:w for s,w in c.items() if s[i]==a},cols-{i}) for a in {s[i] for s in d}) for i in cols)
r=Random(411)
work=budgets()
exact=Counter()
for _ in range(60):
    n=r.randint(2,5)
    pool=list(map(bytes,product(b'ab',repeat=n)))
    d=tuple(r.sample(pool,r.randint(1,min(5,len(pool)))))
    c=Counter({s:r.randint(1,5) for s in pool})
    v=compute(d,c,work)
    z=brute(d,c,set(range(n)))
    assert v[-2]<=z<=v[-1] and evaluate(learn(d,c,0,exact),d,c)==z
print("tiny",dict(exact))
for d in [(b'aa',b'ab'),(b'bb',b'ba'),(b'aa',b'ba')]:
    c=Counter(map(bytes,product(b'abc',repeat=2)))
    print("reversal",d,learn(d,c,1,Counter())[0])
d=tuple(b'a'*60+bytes(s) for s in product(b'ab',repeat=3))
c=Counter(b'a'*60+bytes(s) for s in product(b'abc',repeat=3))
print("prefix",compute(d,c,work))
