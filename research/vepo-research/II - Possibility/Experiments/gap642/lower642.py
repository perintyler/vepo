from event642 import *
from math import log2
def read():
    return {tuple(map(int,s.split()[1:4])):int(s.split()[4]) for s in (Path(__file__).parent/'event.log').read_text().splitlines() if s.startswith('gap ')}
def lower(V,F,w,h):
    q=Query()
    q.root=q.make(0,(1,1,0),None)
    R=reduced(V,F)
    path=[]
    while True:
        fixed,R=simplify_units(R,w)
        V=V-set(map(abs,fixed))
        R=normalize(R)
        X,T,H,O,width,i=profile(q,V,R,w)
        print('shape',width,len(V),i)
        if width<=15:
            result=leaf(X,T,H,O,q,w,h)
            return path,result[1,1,0]
        scores=[]
        for t in [i,-i]:
            w.charge('probes',1,64)
            state=simplify_units(R+[(t,)],w)
            if not state:continue
            units,rows=state
            # A heuristic to choose one branch, never used as a bound.
            value=-len(units)+sum(log2(1-2**-len(c)) for c in rows)
            scores.append((value,t))
        _,t=max(scores)
        path.append(t)
        R=R+[(t,)]
def run():
    gaps=read()
    for p,V,F,G,D in each():
        if p[0]!=16:continue
        w,h=Work(),Work()
        _,free,_=event(F,G,D,w)
        print("start",p)
        try:
            a,n=lower(V-free,F,w,h)
            assert n>0
            g=gaps[p]
            print("lower",*p,a,n)
            print("upper",*p,log2(n),log2(g),64*g/(37*n),64*g*100<37*n)
        except (OverflowError,RecursionError) as exc:print('limit',p,str(exc))
        print('work',p,dict(w),dict(h))
if __name__=='__main__':run()
