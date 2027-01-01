from saturate781 import *
from shape764 import get
def main():
    args=data('double')
    z=EffectSpectrum(*args,delay=8)
    lo,c=get("double")
    assert z.counts=={lo+i:x for i,x in enumerate(c)}
    d=426
    n=z.counts[d]
    byte=[w for _,_,w in args[-1]]
    w=Budget()
    counts=gradient(z,d,len(byte),w)
    def line(folder,prefix):
        path=Path(__file__).parent.parent/folder/'scope.log'
        return next(s for s in path.read_text().splitlines() if s.startswith(prefix))
    assert counts==ast.literal_eval(line("gradient769","counts double 426 ").split("426 ",1)[1])
    print('population',n,dict(z.work),dict(w))
    s=line("pivot777","solution ")
    inc=int(s.split()[1])
    first=frozenset(ast.literal_eval(s[s.index('['):]))
    s=line("bracket772","bound ")
    x,y=ast.literal_eval("("+s[s.index('['):].replace('] [','],[')+")")
    def price(x):
        f,r=z.address(x,Budget())
        assert f==d and z.select(f,r,Budget())==set(x)
        return sum(byte[i] for i in x),sum(n-u if j in x else u for j,u in enumerate(counts))
    L=65536
    assert price(first)==(L,inc)
    u,h=price(x)
    v,k=price(y)
    assert u<L<v and h>inc>k and inc*(v-u)>h*(v-L)+k*(L-u)
    print('gap',u,v,inc*(v-u)-h*(v-L)-k*(L-u))
    a,b=map(int,line("pivot777","point 10 ").split()[2:4])
    forced={400:False,1464:False,1275:False}
    def check(pin):
        gc.collect()
        memory()
        w=Budget()
        try:
            t=run(z,d,counts,byte,L,inc,a,b,pin,w)
            print('result',pin,t[:4] if t else None,dict(w))
            return t
        except OverflowError as e:
            print('unknown',pin,str(e),dict(w))
            return 'unknown'
    t=check(forced)
    if t=='unknown':
        del z
        gc.collect()
        z=EffectSpectrum(*args,delay=2)
        print('fallback',dict(z.work))
        t=check(forced)
        if t=='unknown':return
    results=[t]
    assert all(u[:2]==(inc,L) and u[2]==u[3] for u in results)
    assert sum(u[2] for u in results)==2
    xs=[x for u in results for x in u[-1]]
    assert first in xs and len(set(xs))==2
    for chosen in xs:
        assert price(chosen)==(L,inc)
        bill,_,_,ctrl=witness(*args,chosen,d)
        print('winner',len(chosen),bill,sorted(chosen))
    print('diff',sorted(xs[0]^xs[1]))
if __name__=='__main__':main()
