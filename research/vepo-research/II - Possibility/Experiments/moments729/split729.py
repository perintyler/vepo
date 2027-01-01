from moments729 import *
from image_front import signed
args=data("double")
x,B,F,D,K=args
a=Reform(args)
seq=order(a)[0]
freq=Counter(abs(t) for c in a.rows for t in c)
ids=sorted(a.channels,key=lambda j:(-freq[abs(a.channels[j])],j))
line=Path(__file__).with_name('scope.log').read_text().splitlines()[0]
want=ast.literal_eval(line[line.rindex('('):])
print("digits",len(str(want[0])),len(str(want[1])),want[1]/want[0])
for j in [ids[0],3,ids[len(ids)//2]]:
    result=None
    for y,n in [({j},set()),(set(),{j})]:
        gc.collect()
        z=Moments(seq)
        t=z.finish(z.prepare(a,seq,y,n))
        obs={j:K[j][1]}
        ix=EffectFamily(x,B,set(F)|signed(obs,labels(x,obs)^y),D,K)
        assert bool(ix.count)==bool(t)
        if t:assert ix.root[1]==t[2]
        print(j,int(bool(y)),t,z.w['nodes'])
        result=combine(result,t,False)
        del z,ix
    assert result==want
    print("partition",j,result[2:])
