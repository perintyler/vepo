from simul import *
import itertools
for a,b in itertools.product(range(2),repeat=2):
    target=[0,0,1]
    v=[a,b,a^b]
    i=next(i for i in range(3) if target[i]!=v[i])
    read=next(j for j in range(3) if j!=i)
    assert ok(7^(1<<read),3,{1:1,2:2,4:3},Counter())
    for x in [0,1]:
        out=v.copy()
        out[read]=x
        assert out!=target
d=Relative(2)
d.mk(1,0,1);d.mk(1,1,0)
collect,dp=joint(d)
assert set(collect({1:2,2:3},0))=={1,2}
assert set(collect({1:2,2:3},1))=={3}
n,nodes,row,a,ws,groups,linear=json.loads((Path(sys.argv[1])/'pred.json').read_bytes())
d=Relative(n);d.node=nodes
d.unique={tuple(x):i for i,x in enumerate(nodes) if i>=2}
collect,dp=joint(d)
checks=0
for i,b,z,c,x in ws:
    masks=collect({int(k):v for k,v in row[i].items()},(1<<9)|(1<<61))
    assert max(map(int.bit_count,masks))==c.bit_count()
    checks+=8*len(masks)+2
print('direct closure probes',checks)
print('controls ok')
