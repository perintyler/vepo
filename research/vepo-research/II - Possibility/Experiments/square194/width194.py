from engine194 import *
for k in (5,8,11):
    p={1<<i:0 if i<k else 1<<(i-k) for i in range(2*k)}
    up,lo,order=orders(p,inverse(p))
    for o in (order,list(p)):
        d=DD(o)
        try:
            A=d.direct(up,lo)
            w,r,h=d.histogram(A)
            assert sum(h.values())==9**k
            print(k,o==order,w,r,len(d.edges),d.entries)
        except OverflowError as e:print(k,o==order,'cap',e,len(d.edges),d.entries)
saved={}
for line in Path(__file__).with_name('first.log').read_text().splitlines():
    if not line.startswith('graph '):continue
    _,t,rev,hs=line.split()
    assert hs==saved.setdefault(t,hs)
assert len(saved)==15
for t in ['513','604']:
    h,r=json.loads(saved[t])
    print(t,sum(h.values()),[sum(int(i)*c for i,c in hist.items())/sum(hist.values()) for hist in (h,r)])
print(W)
