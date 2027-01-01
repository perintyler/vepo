from fixed import *
from order_space import OrderSpace, Scheduler, Budget
def tiny_tests():
    rng=Random(12901)
    tested=0
    for n in range(8):
        paths=list(range(n))
        for _ in range(12):
            A=[rng.randrange(1<<n) for _ in range(6)]
            B=[(a&-a)|rng.randrange(1<<n) if a else 0 for a in A]
            s=Scheduler(paths,A,B,Budget())
            p=s.solve()
            if p['lower']!=p['upper']:continue
            good={a for a in permutations(bits(s.universe)) if all(s.cost(x)<=p['upper'] for x in accumulate(a,or_))}
            for t in (0,3,17):
                space=OrderSpace(paths,A,B,p,t)
                rows={tuple(space.decode(i)) for i in range(space.size)}
                assert len(rows)==space.size and good=={a for a in rows if space.accept(a)}
            tested+=1
    print('tiny',tested,flush=True)
if __name__=='__main__':
    tiny_tests()
    known={fields[0]:int(fields[4]) for fields in (line.split() for line in (base/'audit128/third.log').read_text().splitlines())}
    for tag in cases:
        f,_,L=get(tag)
        p=plan(tag)
        paths=sorted(p['order'])
        raw=OrderSpace(paths,f.a,f.b,p,0)
        space=OrderSpace(paths,f.a,f.b,p)
        assert known[tag]<=space.size<=raw.size
        rng=Random(12901)
        attempted=0
        for k in range(64):
            rank,order,tries=space.sample(rng,512-attempted)
            attempted+=tries
            assert set(order)==set(paths) and len(order)==len(paths)
            assert max(f.cost(x) for x in accumulate(space.decode(rank),or_))==L
        work=attempted*sum(m.bit_count() for row in (f.old,f.new) for m in row)+64*f.n*(len(f.old)+len(f.new))
        assert work<=60000000
        print(tag,known[tag]/raw.size,known[tag]/space.size,attempted,work,space.work,flush=True)
