from signed640 import *
from cache640 import count
from random import Random
from ast import literal_eval
def audit():
    rng=Random(640)
    q=Query()
    q.root=q.make(1,q.make(0,(1,2,0),None),q.make(0,(0,1,2),None))
    assert count({1,2,3},[(-2,),(-1,-3)],q,Work())=={(1,2,0):2,(0,1,2):1}
    n=0
    for _ in range(400):
        V=set(range(1,9))
        F=[tuple(t*rng.choice([1,-1]) for t in rng.sample(sorted(V),rng.randint(2,7))) for i in range(rng.randint(2,20))]
        truth={(j,j+1,0) for j in range(3)}
        r=Query()
        def nn(i):
            if i>=6 or not rng.randrange(6):return r.make(0,rng.choice(sorted(truth)),None)
            return r.make(i,nn(i+1),nn(i+1))
        r.root=nn(1)
        xs=[dict(zip(sorted(V),b)) for b in product([False,True],repeat=len(V))]
        expect=Counter(query(r,x) for x in xs if valid(x,F))
        for fn in [algebra,solve,combined]:
            out=fn(V,F,r,Work(),Work())
            assert Counter(out)==expect,(fn.__name__,out,expect)
        assert count(V,F,r,Work())==expect
        n+=1
    print('tiny',n)
def completed(f):
    out={}
    for line in (Path(__file__).parent/f).read_text().splitlines():
        if line.startswith('result'):
            _,a,b,j,mode,text=line.split(' ',5)
            out[(int(a),int(b),int(j)),mode]=literal_eval(text)
    return out
if __name__=='__main__':
    audit()
    A=completed('signed.log')
    for filename in ['main.log','cache.log','product.log']:
        B=completed(filename)
        assert all(A[k]==z for k,z in B.items())
        print('same',filename,len(B))
    for (p,mode),d in A.items():
        if mode=='baseline':continue
        N=sum(d.values())
        assert N==A[p,'baseline']
        print('rate',p,1-d[0,1,0]/N,sum(v for (a,t,g),v in d.items() if t>1)/N)
