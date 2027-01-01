from random import Random
from calibration import plan,run,replay
from reads import Source
ops=0
def step(k):
    global ops
    assert ops+k<=460000
    ops+=k
def test(pool,width,bits,mark,seed):
    rand=Random(seed)
    calls=[]
    positive=[]
    def draw(p,q):
        step(len(p))
        calls.append((p,q))
        row=tuple(rand.binomialvariate(q, .75 if i==mark else .5) for i in p)
        positive.extend(row)
        return row
    step(2)
    r=run(pool,width,bits,2,draw)
    assert r.plan.bits==len(r.commands)<=bits
    assert tuple(calls)==replay(pool,width,bits,2,r.commands)
    assert sum(q for p,q in calls)==r.plan.trials
    idx=pool
    for s in r.plan.stages:
        step(1)
        assert len(idx)==s.size
        winners=sorted(range(s.size),key=lambda j:-positive[j])[:s.keep]
        idx=tuple(idx[i] for i in sorted(winners))
        del positive[:s.size]
    assert not positive and idx==(r.estimate,)
    return int(r.estimate!=mark),r.commands
if __name__=='__main__':
    for n in range(2,24):
        for w in range(1,n+1):
            prev=10**10
            for b in range(2*n+1):
                step(1)
                p=plan(n,w,b,2)
                assert p.trials<=prev and p.bits<=b
                prev=p.trials
    print('layouts',ops)
    for n,w in ((12,3),(90,9),(128,4)):
        pool=tuple(Source('b'*64,str(i)+'.py') for i in range(n))
        for b in (0,32,90,180):
            loss=sum(test(pool,w,b,pool[i%n],223+i)[0] for i in range(256))
            print(n,w,b,loss,'/ 256',ops)
