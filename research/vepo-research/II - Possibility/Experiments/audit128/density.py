from fixed import *
known={}
for source in ['diagram124/first.log','hazards125/second.log','prefix127/fourth.log']:
    for row in (base/source).read_text().splitlines():
        tag,value,*_=row.split() if len(row.split())>=2 else ['','']
        if tag in cases and value.isdigit():known[tag]=int(value)
for tag in cases:
    f,_,L=get(tag)
    count=known[tag]
    den=sum(v*factorial(i)*factorial(f.n-1-i) for b,rel,c in boundary(f,plan(tag),L,Counter()) for i,v in enumerate(c))
    assert 0<count<=den<=factorial(f.n)
    print(tag,f.n,count/den,count/factorial(f.n),count,den)
