from order929 import *

def test():
    rng=Random(929)
    d=Counter()
    for case in range(250):
        n=rng.randint(2,7)
        bits=set(range(1,n+1))
        weights={i:rng.randint(1,3) for i in bits}
        cap=max(weights.values())+rng.randrange(3)
        local=[]
        for _ in range(rng.randrange(14)):
            order=rng.sample(sorted(bits),n)
            k=rng.randint(1,min(3,n-1))
            local.append((set(order[:k]),set(order[k:k+rng.randint(1,3)]),{i for i in [8,9] if rng.randrange(5)==0}))
        w=Budget()
        imgs=[Front(sorted(bits),local,weights,cap,w,tag) for tag in tags]
        cuts=[list(b.exclusions()) for b in imgs]
        assert len(set(b.count(b.layers[0]) for b in imgs))==1
        d['cuts']+=len(cuts[0])
        ext=set().union(*(t for r,a,t in local))
        for outside in subsets(ext):
            previous=reachable(sorted(bits),local,outside,weights,cap,w)[0]
            for idx,target in enumerate(subsets(bits)):
                d['all']+=1
                taken=target|outside
                for b in imgs:assert b.match(b.layers[0],taken)==(idx in previous)
                if idx not in previous:continue
                d['reached']+=1
                x=outside.copy()
                for step in imgs[case%len(imgs)].trace(taken):
                    assert step and not step&x and sum(weights[i] for i in step)<=cap
                    x|=step
                    assert all(not r<=x or x&(a|t) for r,a,t in local)
                assert x==taken
        d['same']+=w['same']
        d['empty']+=w['empty']
    print(json.dumps(d,sort_keys=True))
if __name__=='__main__':test()
