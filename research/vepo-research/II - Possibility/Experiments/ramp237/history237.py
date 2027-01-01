from ramp237 import *

def known():
    D={}
    for line in (Path(__file__).parent.parent/'repeat235'/'pin.log').read_text().splitlines():
        if line.startswith('graph'):continue
        t,k,_,v,a,b,*_=line.split()
        if a==b:D[t,int(k)]=N*int(v)-int(a)
    for line in (Path(__file__).parent.parent/'seam236'/'main.log').read_text().splitlines():
        if line.startswith('exact'):
            _,t,c,a,v=line.split()
            D[t,100000]=int(v)
    assert len(D)==27
    return D
def study(t,kind,g,s,T,h,B,w,k,gold):
    h=h[:len(B)]
    old,A=linear(g,T,h,w)
    L,U=signs(g,A)
    G,S,Q,restore,off=fix(g,s,A,L,U)
    f=Flow()
    v,p,a,b=quotient(G,S,Q,k,N,f)
    u=bound(G,S,Q,k,N,f,a,b)
    full=[[restore(x)for x in path]for path in p]
    assert score(s,A,k,N,*full)==v+N*off
    for path in full:measure(g,s,T,h,path)
    best=N*(old-off)-gold[t,k]
    assert v<=best<=u
    print(t,k,len(S),best-v,u-best,f.arc_visits)
    print('graph',t,k,json.dumps([p,a,b]))
gold=known()
for args in traces():
    if args[1]=='cycle':
        for k in [1,1000,100000]:study(*args,k,gold)
