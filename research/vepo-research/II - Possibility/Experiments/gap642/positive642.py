from lower642 import *
from ast import literal_eval
import topo641 as t
def positive(V,F):
    X=set(V)
    T=[]
    for row in F:
        todo=list(row)
        while len(todo)>3:
            a,b=todo.pop(0),todo.pop(0)
            u=max(X)+1
            X.add(u)
            T.extend([(-u,a,b),(-a,u),(-b,u)])
            todo.append(u)
        T.append(tuple(todo))
    return X,T,set()
def paths():
    result={}
    for s in (Path(__file__).parent/'lower.log').read_text().splitlines():
        if s.startswith('lower '):
            _,a,b,j,part=s.split(' ',4)
            pins,n=part.rsplit(' ',1)
            result[int(a),int(b),int(j)]=literal_eval(pins),int(n)
    return result
def simple(F,free,c,D):
    reach=-c[0]
    # Negating reach deactivates each indexed caller under that reach.
    assert all(reach in pair for pair in D.values() if reach in scope(pair))
    terms=[tuple(-v for v in pair) for pair in D.values() if reach in pair]
    terms.extend([tuple(l for l in row if l!=reach) for row in F if reach in row])
    terms.extend([(-t,) for t in c])
    return terms
def run():
    t.signed=positive
    for p,V,F,G,D in each():
        if p[0]!=16:continue
        _,free,c=event(F,G,D,Work())
        A=V-free
        inputs=simple(F,free,c,D)
        pins,n=paths()[p]
        for name,clauses,expected in [('lower',[(i,) for i in pins],n),('event',inputs,read()[p])]:
            w,h=Work(),Work()
            print('start',p,name)
            try:
                val=scalar(A,F+clauses,w,h)
                print('equal',p,name,val==expected)
                assert val==expected
            except (OverflowError,RecursionError) as exc:print('limit',p,name,str(exc))
            print('work',p,name,dict(w))
if __name__=='__main__':run()
