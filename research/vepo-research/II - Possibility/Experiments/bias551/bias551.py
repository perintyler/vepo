from fast550 import *
from fractions import Fraction

def begin():
    a,F,C,T,W,base=problem()
    fixed,R,components,loss=family(a,C,T,W,F)
    D=[]
    for state in map(read_snapshot,REFS):
        image=observe(a.atlas.paths,state,Work())
        x,_=invert(a.atlas,image,a.source,a.rules,a.archive,Work())
        for i,r in a.gates.items():x[i]=satisfies(r,x)
        D.append(x)
    winners=[fixed.copy(),fixed.copy()]
    for *_,opts in local(components,F,fixed,D,Work()):
        for i,(cost,n,z) in enumerate(opts):
            assert n==1
            winners[i].update(z)
    return a,F,C,D,winners

def switch(C,F,N,x,d,w):
    hard=defaultdict(list)
    view=defaultdict(list)
    for c in C:
        assert satisfies(c,x)
        for i in c:hard[abs(i)].append(c)
    for row in F:
        for i in {abs(row[2]),abs(row[3])}:view[i].append(row)
    ratios=[]
    for i in x:
        z=x|{i:not x[i]}
        w.charge('copy',len(x))
        w.charge('scan',sum(map(len,hard[i])))
        if not all(satisfies(c,z) for c in hard[i]):continue
        S=view[i]
        w.charge('score',4*len(S))
        improve=dist(S,x,d)-dist(S,z,d)
        if improve>0:
            diff=objective(S,N,z)-objective(S,N,x)
            assert diff>0
            ratios.append((Fraction(diff,improve),i))
    return sorted(ratios)

def weighted(F,N,d,t):
    p,q=t.numerator,t.denominator
    base=0
    T,W=[],[]
    for path,j,r,g,b,v in F:
        left=b*(q*v+p*presence(d,r,g))
        right=b*(q*(N-v)+p*(not presence(d,r,g)))
        base+=min(left,right)
        if left!=right:
            T.append(soft(r,g,left>right))
            W.append(abs(left-right))
    return T,W,base

def optimize(C,F,N,x,d,t,w):
    T,W,base=weighted(F,N,d,t)
    Q,v,n,y=refine(C,T,W,w)
    q=t.denominator
    prev=q*objective(F,N,x)+t.numerator*dist(F,x,d)
    print('core',len(Q),len(y),n,'gap',float(Fraction(prev-v-base,q*N)),dict(w))
    assert v+base<=prev
    if v+base==prev:return None
    fixed,I=extensions(x,C,T,y,w)
    assert I[0]
    z=fixed|address(I,0,w)
    assert q*objective(F,N,z)+t.numerator*dist(F,z,d)==v+base
    return z

def main():
    a,F,C,D,X=begin()
    N=a.total
    for j,(d,x) in enumerate(zip(D,X)):
        w=Work()
        raw=min(abs(N-2*v) for p,t,r,g,b,v in F if N!=2*v and presence(d,r,g)!=(v*2>N))
        ratios=switch(C,F,N,x,d,w)
        print('single',j,len(ratios),[(float(t/N),i) for t,i in ratios[:4]],raw/N,dict(w))
        t,i=ratios[0]
        z=x|{i:not x[i]}
        v=objective(F,N,x)
        u=dist(F,x,d)
        print('initial',j,float(Fraction(1,N*u)),u)
        w=Work()
        for step in range(30):
            assert t==Fraction(objective(F,N,z)-v,u-dist(F,z,d))
            y=optimize(C,F,N,x,d,t,w)
            if y is None:
                print('boundary',j,float(t/N),t/N,u-dist(F,z,d),[i for i in x if z[i]!=x[i]])
                image=build(a,z)
                print('witness',fingerprint(image),check(variants(a),PATH,image))
                break
            new=Fraction(objective(F,N,y)-v,u-dist(F,y,d))
            assert 0<new<t
            z,t=y,new
        else:raise OverflowError('iterations')
if __name__=='__main__':main()
