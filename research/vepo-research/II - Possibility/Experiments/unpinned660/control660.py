from unp660 import *
def possible(rows):
    return any(valid({1:a,2:True},rows) for a in (False,True))
assert possible([(1,)]) and not possible([(1,),(-1,-2)]) and possible([(-1,-2)])
rows=[json.loads(l[7:]) for l in Path(__file__).with_name("exact.log").read_text().splitlines() if l.startswith("family ")]
for a,b in zip(rows[::2],rows[1::2],strict=True):
    assert a[0]==b[0] and a[1] and not b[1] and a[2:]==b[2:]
    print('matched',a[0],len(a[2])+len(a[3]),prod(map(len,a[3])))
for p,V,B,T,D,records in instances():
    guards=next(set(g) for i,v,f,g,d,k in data() if i==p)
    F=next(set(C) for pair,z,C,E,d,ex in formulas() if pair==p[:2])
    w=Work()
    for target in [F,B|T]:
        unguarded=F if target==F else (B|T)-guards-{(-1,),(-2,)}
        full=Projection(V,sorted(unguarded),D)
        guarded=Projection(V,sorted(unguarded|guards),D)
        print('endpoints',p,target==F,len(list(missed(full,guarded,w))),len(list(missed(guarded,full,w))))
