from bias551 import *
from decimal import Decimal
a,F,C,D,X=begin()
lines=Path(__file__).with_name('main.log').read_text().splitlines()
for row in lines:
    if not row.startswith('boundary'):continue
    key,j,_,value,gain,bits=row.split(' ',5)
    idx=int(j)
    ratio=Fraction(value)
    x,d=X[idx],D[idx]
    z=x.copy()
    for v in json.loads(bits):z[v]=not z[v]
    delta=dist(F,x,d)-dist(F,z,d)
    assert int(gain)==delta and all(satisfies(c,z) for c in C)
    assert ratio==Fraction(objective(F,a.total,z)-objective(F,a.total,x),a.total*delta)
    raw=min(abs(a.total-2*v) for p,t,r,g,b,v in F if a.total!=2*v and presence(d,r,g)!=(v*2>a.total))
    print('bound',idx,Decimal(1)/(a.total*dist(F,x,d)),float(Fraction(raw,a.total)/ratio),raw*ratio.denominator==a.total*ratio.numerator)
    streams=dict(zip(a.atlas.paths,a.atlas.streams))
    for p,t,r,g,b,v in F:
        if presence(x,r,g)==presence(z,r,g):continue
        print('label',p,t,r,g,b,presence(z,r,g),presence(d,r,g),streams[p][t][1][:70])
