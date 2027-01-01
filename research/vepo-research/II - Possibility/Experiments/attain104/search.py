from bounds import *
from random import Random

def shift(plan,need,z):
    norm,steps=plan
    c=0
    for b,r,y in steps:
        if ((need&y).bit_count()+(c&r).bit_count())&1:c|=b
    return c^z if norm else c

def profile(t,x,plans,w):
    need=x^t.fill(x,mask(t.d,t.A,x))
    z=digit(79)&~x
    y=x|z
    other=y^t.fill(y,mask(t.d,t.A,y)) if t.cells else 0
    w['plans']+=len(plans)
    assert w['plans']<=10000000
    return len({0}|{shift(p,other if p[0] else need,z) for p in plans})
def verify(t,x):
    w=Counter()
    expected=actual(t,x,w)
    seen={}
    for i,m in enumerate(expected):
        k,mode=t.route(i,x)
        if k not in seen:seen[k]=t.anchor(k)
        assert not m&(x^seen[k])
    return len(seen),w['visits']

def run(tag):
    t=Router(tag)
    plans,sp=stage(t)
    bound=json.loads((base/f'pack103/{tag}.json').read_bytes())
    fixed=(sum(map(digit,CONTROLS))|digit(79)) if t.cells else 0
    rng=Random(10401)
    w=Counter()
    best=0
    for top,_,_,k,v in sorted(bound,reverse=True):
        if top<=best:break
        control=sum(digit(c) for j,c in enumerate(CONTROLS) if k>>j&1)|v*digit(79)
        for trial in range(4000):
            x=(rng.getrandbits(t.d.n)&~fixed)|control
            score=profile(t,x,plans[k],w)
            if score>best:
                best=score
                witness=x
                print('progress',tag,k,v,score,trial,flush=True)
            if best==top:break
    n,visits=verify(t,witness)
    assert n>=best
    result=tag,witness,n,visits,t.d.visits,w['plans']
    print('verified',*result,flush=True)
    return result
if __name__=='__main__':
    Path(sys.argv[1],'witness.json').write_text(json.dumps([run(tag) for tag in ['021','402','513','604','615']]))
