from joined697 import *
from image_policy import ImagePolicy
def price(p,choices,I):
    charge=frozenset(choices[i][1] for i in I)
    files={p.chunks[j][0] for j in charge}
    n=sum(p.chunks[j][2] for j in charge)
    return {((c[0]+len(files),c[1]+n,c[2]+len(I)),d|charge) for c,d in p.effects}
def samples(p,x,V,b,opts,U):
    rng=Random(697)
    total=Work()
    for k in range(18):
        I=set(U) if k==0 else {i for i in sorted(U) if opts[i][1]!=opts[i][0]} if k==1 else {i for i in sorted(U) if rng.randrange(2)}
        z=toggle(x,I)
        goal=price(p,opts,I)
        solver=ImageFront(z,p.base,p.final,p.callers,p.chunks)
        assert set(solver.effects())==goal
        for t,n in solver.work.items():total.charge(t,n)
        print('sample',k,len(I),min(c for c,d in goal),solver.work['states'])
    print('total',dict(total))
    for I in [{1545},{1546},{1545,1546}]:
        z=toggle(x,I)
        if not valid(z,p.base):continue
        sol=ImageFront(z,p.base,p.final,p.callers,p.chunks)
        actual=set(sol.effects())
        print('shared',sorted(I),actual==price(p,opts,I),[(c,sorted(d-p.paid)) for c,d in sorted(actual)])
if __name__=='__main__':samples(*run())
