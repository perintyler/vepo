from prefix169 import *
from itertools import permutations
def run():
    rng=Random(16901)
    total=0
    for trial in range(56):
        n=1+trial%7
        rows=[(rng.randrange(20),rng.randrange(1<<n),rng.randrange(1<<n)) for _ in range(6)]
        opt=[min(cost(m,rows) for m in range(1<<n) if m.bit_count()==i) for i in range(n+1)]
        expected=[evaluate(q,rows,opt) for q in permutations(bits((1<<n)-1))]
        total+=len(expected)
        (a,_),(b,_)=paths(n,rows,opt,Work())
        assert a==min(expected) and b==min(expected,key=lambda x:x[::-1])
    print('tiny',total)
    for t,n,p,rows in graphs():
        w=Work()
        L=[v for v,c,m in ranks(compile_cost(n,rows,w),w)]
        b=Work()
        ans=paths(n,rows,L,b,False)
        assert all(evaluate(q,rows,L)==v for v,q in ans)
        print(t,[v for v,q in ans],dict(b))
if __name__=='__main__':run()
